from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from app.db.database import get_session
from app.models import MedicalImage, User
from app.core.security import decode_token
from fastapi.security import HTTPBearer

router = APIRouter(prefix="/clinician", tags=["clinician"])
security = HTTPBearer()

def get_current_user(token=Depends(security), session: Session = Depends(get_session)):
    try:
        payload = decode_token(token.credentials)
        user_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def clinician_required(user: User = Depends(get_current_user)):
    if user.role != "clinician":
        raise HTTPException(status_code=403, detail="Clinician access required")
    return user

@router.get("/all", response_model=List[MedicalImage])
def get_all_images(user: User = Depends(clinician_required), session: Session = Depends(get_session)):
    statement = select(MedicalImage).order_by(MedicalImage.uploaded_at.desc())
    images = session.exec(statement).all()
    return images

@router.post("/comment/{image_id}")
def add_comment(image_id: int, comment: str, user: User = Depends(clinician_required), session: Session = Depends(get_session)):
    img = session.get(MedicalImage, image_id)
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")
    img.summary = (img.summary or "") + f"\n\n🩺 Clinician note: {comment}"
    session.add(img)
    session.commit()
    session.refresh(img)
    return {"message": "Comment added", "summary": img.summary}
