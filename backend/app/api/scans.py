import asyncio
import math
import uuid
import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.concurrency import run_in_threadpool
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func, or_

from app.core import rate_limit
from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, Scan
from app.schemas.scan import ScanResponse, ScanSummaryItem, ScanPage, ScanStats, TimelinePoint
from app.services.email_parser import email_parser
from app.services.url_engine import url_engine
from app.services.text_classifier import text_classifier
from app.services.qr_decoder import qr_decoder, InvalidQRImage
from app.services.ml_fusion import ml_fusion

router = APIRouter(prefix="/scans", tags=["Scans"])

CHANNELS = ("email", "sms", "whatsapp", "qr")
TIERS = ("Critical", "High", "Medium", "Low")
# Each link costs up to a few RDAP lookups; a message stuffed with links must not tie up the server
MAX_LINKS_ANALYZED = 25
_SUMMARY_COLUMNS = (Scan.id, Scan.channel, Scan.risk_score, Scan.risk_tier, Scan.detected_category, Scan.created_at)


def _summary(row) -> ScanSummaryItem:
    return ScanSummaryItem(id=row.id, channel=row.channel, risk_score=row.risk_score, risk_tier=row.risk_tier,
                           detected_category=row.detected_category, created_at=row.created_at)


def _tier_label(tier: Optional[str]) -> str:
    t = (tier or "").strip().capitalize()
    return t if t in TIERS else "Low"

@router.post("", response_model=ScanResponse)
async def create_scan(
    channel: str = Form(...),
    content: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    is_forwarded_many_times: Optional[bool] = Form(False),
    is_group_chat: Optional[bool] = Form(False),
    has_apk_attachment: Optional[bool] = Form(False),
    email_subject: Optional[str] = Form(None),
    email_sender: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    channel_clean = channel.lower().strip()
    if channel_clean not in CHANNELS:
        raise HTTPException(status_code=400, detail="Invalid channel. Must be email, sms, whatsapp, or qr.")

    await rate_limit.hit(f"scan-user:{current_user.id}", settings.RATE_LIMIT_SCANS_PER_USER,
                         "You're scanning too quickly. Please wait a moment and try again.")

    if content and len(content) > settings.MAX_SCAN_TEXT_CHARS:
        raise HTTPException(status_code=413, detail=f"Message is too long (max {settings.MAX_SCAN_TEXT_CHARS:,} characters).")
    if (email_subject and len(email_subject) > 1000) or (email_sender and len(email_sender) > 1000):
        raise HTTPException(status_code=400, detail="Email subject or sender is too long.")

    raw_text = content or ""
    if channel_clean == "email":
        prefix_parts = []
        if email_sender and email_sender.strip():
            prefix_parts.append(f"From: {email_sender.strip()}")
        if email_subject and email_subject.strip():
            prefix_parts.append(f"Subject: {email_subject.strip()}")
        if prefix_parts:
            prefix = "\n".join(prefix_parts)
            raw_text = f"{prefix}\n\n{raw_text}" if raw_text else prefix

    decoded_qr_url = None

    # Handle QR Upload Image channel
    has_valid_file = bool(file and file.filename and len(file.filename.strip()) > 0)
    if channel_clean == "qr":
        if not has_valid_file:
            if not raw_text:
                raise HTTPException(status_code=400, detail="Please upload a QR code image screenshot or enter a link.")
            decoded_qr_url = raw_text.strip()
        else:
            try:
                # Size is known before reading: Starlette spools the part and records it
                if file.size is not None and file.size > settings.MAX_QR_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail=f"Image is too large (max {settings.MAX_QR_UPLOAD_BYTES // (1024 * 1024)} MB).")
                contents = await file.read(settings.MAX_QR_UPLOAD_BYTES + 1)
                if not contents or len(contents) == 0:
                    if raw_text:
                        decoded_qr_url = raw_text.strip()
                    else:
                        raise HTTPException(status_code=400, detail="Uploaded QR image file is empty.")
                else:
                    try:
                        # CPU-bound OpenCV work: keep it off the event loop so other requests aren't stalled
                        decoded = await run_in_threadpool(qr_decoder.decode_qr_image_bytes, contents)
                    except InvalidQRImage as e:
                        raise HTTPException(status_code=413 if str(e).startswith("Image is too large") else 400, detail=str(e))
                    if not decoded:
                        if raw_text:
                            decoded_qr_url = raw_text.strip()
                        else:
                            raise HTTPException(status_code=400, detail="Could not decode a valid QR code from the uploaded image. Please ensure the QR code is clear.")
                    else:
                        decoded_qr_url = decoded
                        raw_text = decoded_qr_url
            except HTTPException:
                raise
            except Exception as e:
                print(f"QR file processing exception: {e}")
                if raw_text:
                    decoded_qr_url = raw_text.strip()
                else:
                    raise HTTPException(status_code=400, detail="Error processing QR image file.")

    if not raw_text and not decoded_qr_url:
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")

    # Step 1: Extract URLs & run Zero-Day URL Threat Engine (Phase 3)
    text_to_search_urls = decoded_qr_url if decoded_qr_url else raw_text
    extracted_url_items = url_engine.extract_urls(text_to_search_urls)[:MAX_LINKS_ANALYZED]
    
    # Together, not one by one: each link may wait a few seconds for the domain age service
    link_analysis_results = list(await asyncio.gather(*(url_engine.analyze_url(item) for item in extracted_url_items)))

    # Step 2: Email Header Parsing if channel == 'email' (Phase 2)
    header_analysis_result = None
    if channel_clean == "email":
        header_analysis_result = email_parser.parse_raw_email(raw_text)

    # Step 3: Multilingual Text Classification & Keyword Extraction
    if channel_clean == "qr" and decoded_qr_url:
        is_plain_link = raw_text.strip() == decoded_qr_url.strip() or any(
            raw_text.strip().lower().startswith(p) for p in ["http://", "https://", "upi://", "www."]
        )
        if is_plain_link:
            category = "QR Code / Direct Web Link"
            text_prob = 0.0
            detected_lang = "Neutral / Direct Link"
            extracted_keywords = []
        else:
            category, text_prob, detected_lang = text_classifier.classify_text_intent(raw_text)
            extracted_keywords = text_classifier.extract_suspicious_keywords(raw_text)
    else:
        category, text_prob, detected_lang = text_classifier.classify_text_intent(raw_text)
        extracted_keywords = text_classifier.extract_suspicious_keywords(raw_text)

    # Step 4: ML Fusion Engine & SHAP Explainability
    fusion_result = ml_fusion.calculate_risk_fusion(
        channel=channel_clean,
        text_intent_category=category,
        text_prob=text_prob,
        header_analysis=header_analysis_result or {},
        link_analysis=link_analysis_results,
        is_forwarded_many_times=bool(is_forwarded_many_times),
        is_group_chat=bool(is_group_chat),
        has_apk_attachment=bool(has_apk_attachment)
    )

    # Step 5: Generate Security Recommendations & Actionable Guidance
    security_recs = text_classifier.generate_security_recommendations(
        category=category,
        risk_tier=fusion_result["risk_tier"],
        keywords=extracted_keywords,
        links=link_analysis_results
    )

    scan_id = f"scn_{uuid.uuid4().hex[:10]}"
    new_scan = Scan(
        id=scan_id,
        user_id=current_user.id,
        channel=channel_clean,
        raw_input=raw_text,
        risk_score=fusion_result["risk_score"],
        risk_tier=fusion_result["risk_tier"],
        detected_category=category,
        detected_language=detected_lang,
        header_analysis=header_analysis_result,
        link_analysis=link_analysis_results,
        shap_explanations=fusion_result["shap_explanations"],
        decoded_qr_url=decoded_qr_url,
        created_at=datetime.datetime.utcnow()
    )

    db.add(new_scan)
    await db.commit()
    await db.refresh(new_scan)

    return ScanResponse(
        id=new_scan.id,
        user_id=new_scan.user_id,
        channel=new_scan.channel,
        raw_input=new_scan.raw_input,
        risk_score=new_scan.risk_score,
        risk_tier=new_scan.risk_tier,
        detected_category=new_scan.detected_category,
        detected_language=new_scan.detected_language,
        header_analysis=header_analysis_result,
        link_analysis=link_analysis_results or [],
        shap_explanations=new_scan.shap_explanations or [],
        suspicious_keywords=extracted_keywords,
        security_recommendations=security_recs,
        decoded_qr_url=new_scan.decoded_qr_url,
        created_at=new_scan.created_at
    )

@router.get("", response_model=List[ScanSummaryItem])
async def list_scans(
    limit: int = Query(20, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Most recent scans (simple list, kept for existing clients). The web app uses /scans/page and /scans/stats."""
    stmt = (select(*_SUMMARY_COLUMNS).where(Scan.user_id == current_user.id)
            .order_by(desc(Scan.created_at)).offset(offset).limit(limit))
    return [_summary(r) for r in (await db.execute(stmt)).all()]


@router.get("/page", response_model=ScanPage)
async def list_scans_page(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    channel: Optional[str] = Query(None, max_length=20),
    risk_tier: Optional[str] = Query(None, max_length=20),
    search: Optional[str] = Query(None, max_length=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """One page of the caller's own scans, filtered and counted in the database."""
    base = [Scan.user_id == current_user.id]  # ownership: every query below starts from this
    if channel and channel.lower() in CHANNELS:
        base.append(func.lower(Scan.channel) == channel.lower())
    if search and search.strip():
        term = "%" + search.strip().lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        base.append(or_(
            func.lower(Scan.detected_category).like(term, escape="\\"),
            func.lower(Scan.id).like(term, escape="\\"),
            func.lower(Scan.channel).like(term, escape="\\"),
        ))

    tier_rows = (await db.execute(
        select(func.lower(Scan.risk_tier), func.count()).where(*base).group_by(func.lower(Scan.risk_tier))
    )).all()
    tier_counts = {t: 0 for t in TIERS}
    for tier, n in tier_rows:
        tier_counts[_tier_label(tier)] += n

    conds = list(base)
    if risk_tier and risk_tier.capitalize() in TIERS:
        conds.append(func.lower(Scan.risk_tier) == risk_tier.lower())
        total = tier_counts[risk_tier.capitalize()]
    else:
        total = sum(tier_counts.values())

    total_pages = max(1, math.ceil(total / page_size))
    rows = (await db.execute(
        select(*_SUMMARY_COLUMNS).where(*conds).order_by(desc(Scan.created_at), desc(Scan.id))
        .offset((page - 1) * page_size).limit(page_size)
    )).all()
    return ScanPage(items=[_summary(r) for r in rows], total=total, page=page, page_size=page_size,
                    total_pages=total_pages, tier_counts=tier_counts)


@router.get("/stats", response_model=ScanStats)
async def scan_stats(
    days: int = Query(14, ge=1, le=90),
    tz_offset_minutes: int = Query(0, ge=-840, le=840, description="JavaScript Date.getTimezoneOffset() of the caller"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Dashboard aggregates over ALL of the caller's scans, computed in the database (no row cap)."""
    owner = Scan.user_id == current_user.id
    total, avg = (await db.execute(select(func.count(), func.avg(Scan.risk_score)).where(owner))).one()

    by_tier = {t: 0 for t in TIERS}
    for tier, n in (await db.execute(
        select(func.lower(Scan.risk_tier), func.count()).where(owner).group_by(func.lower(Scan.risk_tier))
    )).all():
        by_tier[_tier_label(tier)] += n

    by_channel = {c: 0 for c in CHANNELS}
    for ch, n in (await db.execute(
        select(func.lower(Scan.channel), func.count()).where(owner).group_by(func.lower(Scan.channel))
    )).all():
        if ch in by_channel:
            by_channel[ch] += n

    # Daily buckets in the caller's local time (created_at is stored as naive UTC)
    shift = datetime.timedelta(minutes=tz_offset_minutes)
    local_today = (datetime.datetime.utcnow() - shift).date()
    first_day = local_today - datetime.timedelta(days=days - 1)
    since_utc = datetime.datetime.combine(first_day, datetime.time()) + shift
    buckets = {first_day + datetime.timedelta(days=i): TimelinePoint(date=(first_day + datetime.timedelta(days=i)).isoformat())
               for i in range(days)}
    for created_at, tier in (await db.execute(
        select(Scan.created_at, Scan.risk_tier).where(owner, Scan.created_at >= since_utc)
    )).all():
        point = buckets.get((created_at - shift).date())
        if not point:
            continue
        label = _tier_label(tier)
        if label in ("Critical", "High"):
            point.high += 1
        elif label == "Medium":
            point.medium += 1
        else:
            point.low += 1

    return ScanStats(total=total or 0, average_risk=round(avg, 2) if avg is not None else None,
                     by_tier=by_tier, by_channel=by_channel, timeline=list(buckets.values()))

@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan_details(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Ownership enforced in the query: other users' scans are indistinguishable from missing ones
    stmt = select(Scan).where(Scan.id == scan_id, Scan.user_id == current_user.id)
    result = await db.execute(stmt)
    scan = result.scalar_one_or_none()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    extracted_keywords = text_classifier.extract_suspicious_keywords(scan.raw_input)
    security_recs = text_classifier.generate_security_recommendations(
        category=scan.detected_category,
        risk_tier=scan.risk_tier,
        keywords=extracted_keywords,
        links=scan.link_analysis or []
    )

    shap_exps = scan.shap_explanations
    if not shap_exps:
        _, text_prob, _ = text_classifier.classify_text_intent(scan.raw_input)
        fusion_result = ml_fusion.calculate_risk_fusion(
            channel=scan.channel,
            text_intent_category=scan.detected_category,
            text_prob=text_prob,
            header_analysis=scan.header_analysis or {},
            link_analysis=scan.link_analysis or []
        )
        shap_exps = fusion_result.get("shap_explanations", [])

    return ScanResponse(
        id=scan.id,
        user_id=scan.user_id,
        channel=scan.channel,
        raw_input=scan.raw_input,
        risk_score=scan.risk_score,
        risk_tier=scan.risk_tier,
        detected_category=scan.detected_category,
        detected_language=scan.detected_language,
        header_analysis=scan.header_analysis,
        link_analysis=scan.link_analysis or [],
        shap_explanations=shap_exps or [],
        suspicious_keywords=extracted_keywords,
        security_recommendations=security_recs,
        decoded_qr_url=scan.decoded_qr_url,
        created_at=scan.created_at
    )

@router.delete("/{scan_id}")
async def delete_scan(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Deletes a scan record by ID (owner only)."""
    stmt = select(Scan).where(Scan.id == scan_id, Scan.user_id == current_user.id)
    result = await db.execute(stmt)
    scan = result.scalar_one_or_none()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    await db.delete(scan)
    await db.commit()
    return {"message": "Scan deleted successfully", "id": scan_id}
