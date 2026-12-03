from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.user import Scan, User
from app.core.security import get_current_user
from app.services.pdf_exporter import pdf_exporter
from app.services.excel_exporter import excel_exporter

router = APIRouter(prefix="/scans", tags=["Export"])

@router.get("/{scan_id}/export")
async def export_scan_report(
    scan_id: str,
    format: str = "pdf",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Owner only: other users' scans are indistinguishable from missing ones
    stmt = select(Scan).where(Scan.id == scan_id, Scan.user_id == current_user.id)
    result = await db.execute(stmt)
    scan = result.scalar_one_or_none()

    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found")

    from app.services.text_classifier import text_classifier
    security_recs = text_classifier.generate_security_recommendations(
        category=scan.detected_category,
        risk_tier=scan.risk_tier,
        keywords=[],
        links=scan.link_analysis or []
    )

    user_name = current_user.display_name or "User"
    user_contact = getattr(current_user, "email", None) or getattr(current_user, "phone_or_email", "")

    scan_dict = {
        "id": scan.id,
        "channel": scan.channel,
        "raw_input": scan.raw_input,
        "risk_score": scan.risk_score,
        "risk_tier": scan.risk_tier,
        "detected_category": scan.detected_category,
        "detected_language": scan.detected_language,
        "header_analysis": scan.header_analysis or {},
        "link_analysis": scan.link_analysis or [],
        "shap_explanations": scan.shap_explanations or [],
        "decoded_qr_url": scan.decoded_qr_url,
        "created_at": scan.created_at.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "security_recommendations": security_recs,
        "submitted_by": f"{user_name} ({user_contact})" if user_contact else user_name
    }

    if format.lower() == "json":
        return JSONResponse(
            content=scan_dict,
            headers={"Content-Disposition": f"attachment; filename=threatscan_{scan.id}.json"}
        )

    if format.lower() in ("xlsx", "excel"):
        xlsx_bytes = excel_exporter.generate_scan_xlsx(scan_dict)
        return Response(
            content=xlsx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=threatscan_{scan.id}.xlsx"}
        )

    # Export to PDF (default format)
    pdf_bytes = pdf_exporter.generate_scan_pdf(scan_dict)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=threatscan_{scan.id}.pdf"}
    )

