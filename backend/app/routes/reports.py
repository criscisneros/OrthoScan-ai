from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlmodel import Session
from app.db.database import get_session
from app.models import MedicalImage
from app.core.security import decode_token
from fastapi.security import HTTPBearer
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

router = APIRouter(prefix="/reports", tags=["reports"])
security = HTTPBearer()

def get_current_user_id(token=Depends(security)):
    try:
        payload = decode_token(token.credentials)
        return int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/{image_id}/pdf")
def report_pdf(image_id: int, user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)):
    img = session.get(MedicalImage, image_id)
    if not img or img.owner_id != user_id:
        raise HTTPException(status_code=404, detail="Report not found")

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica", 12)
    c.drawString(50, 750, f"HealthScan Report — Image #{img.id}")
    c.drawString(50, 730, f"Prediction: {img.prediction or 'N/A'}")
    c.drawString(50, 710, f"Confidence: {img.confidence or 0:.1f}%")
    c.drawString(50, 690, "Summary:")
    text = img.summary or ""
    y = 670
    for line in text.split("\n"):
        c.drawString(60, y, line[:90])
        y -= 16
    c.showPage()
    c.save()
    buffer.seek(0)
    return FileResponse(buffer, filename=f"HealthScan_Report_{img.id}.pdf", media_type="application/pdf")
