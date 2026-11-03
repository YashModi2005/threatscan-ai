import uuid
import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, Scan
from app.schemas.scan import ScanResponse, ScanSummaryItem
from app.services.email_parser import email_parser
from app.services.url_engine import url_engine
from app.services.text_classifier import text_classifier
from app.services.qr_decoder import qr_decoder
from app.services.ml_fusion import ml_fusion

router = APIRouter(prefix="/scans", tags=["Scans"])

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
    if channel_clean not in ["email", "sms", "whatsapp", "qr"]:
        raise HTTPException(status_code=400, detail="Invalid channel. Must be email, sms, whatsapp, or qr.")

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
                contents = await file.read()
                if not contents or len(contents) == 0:
                    if raw_text:
                        decoded_qr_url = raw_text.strip()
                    else:
                        raise HTTPException(status_code=400, detail="Uploaded QR image file is empty.")
                else:
                    decoded = qr_decoder.decode_qr_image_bytes(contents)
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
    extracted_url_items = url_engine.extract_urls(text_to_search_urls)
    
    link_analysis_results = []
    for item in extracted_url_items:
        analyzed_link = await url_engine.analyze_url(item)
        link_analysis_results.append(analyzed_link)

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
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stmt = select(Scan).where(Scan.user_id == current_user.id).order_by(desc(Scan.created_at)).limit(limit)
    result = await db.execute(stmt)
    scans = result.scalars().all()
    
    return [
        ScanSummaryItem(
            id=s.id,
            channel=s.channel,
            risk_score=s.risk_score,
            risk_tier=s.risk_tier,
            detected_category=s.detected_category,
            created_at=s.created_at
        ) for s in scans
    ]

@router.get("/{scan_id}", response_model=ScanResponse)
async def get_scan_details(
    scan_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    stmt = select(Scan).where(Scan.id == scan_id)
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
    """Deletes a scan record by ID."""
    stmt = select(Scan).where(Scan.id == scan_id)
    result = await db.execute(stmt)
    scan = result.scalar_one_or_none()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    await db.delete(scan)
    await db.commit()
    return {"message": "Scan deleted successfully", "id": scan_id}
