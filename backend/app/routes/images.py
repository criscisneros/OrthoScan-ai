import os, uuid, requests
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.security import HTTPBearer
from sqlmodel import Session, select
from app.db.database import get_session
from app.models import MedicalImage, User
from app.core.config import settings
from app.core.security import decode_token
from typing import List

router = APIRouter(prefix="/images", tags=["images"])
security = HTTPBearer()

def get_current_user_id(token=Depends(security)):
    try:
        payload = decode_token(token.credentials)
        return int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

# Simple local classifier fallback if OPENAI_API_KEY is not set
def simple_local_classifier(path_or_url: str):
    label = "normal"
    conf = 50.0
    low = path_or_url.lower()
    if "fracture" in low:
        label = "possible fracture"
        conf = 75.0
    elif "chest" in low:
        label = "possible chest anomaly"
        conf = 65.0
    else:
        conf = 55.0
    return label, conf

def analyze_with_openai(image_path_or_url: str):
    if not settings.OPENAI_API_KEY:
        return simple_local_classifier(image_path_or_url)
    try:
        import openai
        openai.api_key = settings.OPENAI_API_KEY
        prompt = (
            "You are a medical assistant. Provide a one-phrase label (e.g., 'normal', 'possible fracture') "
            "and a confidence percentage for this image. Return exactly: LABEL | CONFIDENCE%\n\n"
            f"Image path or URL: {image_path_or_url}"
        )
        res = openai.Completion.create(model="text-davinci-003", prompt=prompt, max_tokens=60, temperature=0)
        text = res.choices[0].text.strip()
        if "|" in text:
            parts = [p.strip() for p in text.split("|")]
            label = parts[0]
            conf = 0.0
            if len(parts) > 1:
                try:
                    conf = float("".join(ch for ch in parts[1] if (ch.isdigit() or ch=='.')))
                except:
                    conf = 0.0
            return label, conf
        return text, 0.0
    except Exception as e:
        print("OpenAI analyze error:", e)
        return simple_local_classifier(image_path_or_url)

@router.post("/upload")
async def upload_image(file: UploadFile = File(...), user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)):
    # Ensure uploads dir exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    filepath = os.path.join(settings.UPLOAD_DIR, unique_name)
    with open(filepath, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    # For local mode, we expose static path via /static/<filename>
    url = f"/static/{unique_name}"

    image = MedicalImage(filename=unique_name, url=url, owner_id=user_id)
    session.add(image)
    session.commit()
    session.refresh(image)

    # Analyze (OpenAI or simple local)
    label, conf = analyze_with_openai(filepath)
    image.prediction = label
    image.confidence = conf

    # Generate a short summary (use OpenAI if available)
    if settings.OPENAI_API_KEY:
        try:
            import openai
            openai.api_key = settings.OPENAI_API_KEY
            prompt = (
                "You are a helpful medical assistant. Given this short label and confidence, write a 1-2 sentence summary in plain English for a patient.\n\n"
                f"Label: {label}\nConfidence: {conf:.1f}%\n\nSummary:"
            )
            res = openai.Completion.create(model="text-davinci-003", prompt=prompt, max_tokens=80, temperature=0.2)
            summary = res.choices[0].text.strip()
        except Exception as e:
            print("OpenAI summary failed:", e)
            summary = ""
    else:
        summary = f"AI label: {label}. Confidence: {conf:.1f}%."

    image.summary = summary
    session.add(image)
    session.commit()
    session.refresh(image)

    return {"id": image.id, "url": image.url, "prediction": image.prediction, "confidence": image.confidence, "summary": image.summary}

@router.get("/", response_model=List[MedicalImage])
def list_images(user_id: int = Depends(get_current_user_id), session: Session = Depends(get_session)):
    statement = select(MedicalImage).where(MedicalImage.owner_id == user_id).order_by(MedicalImage.uploaded_at.desc())
    images = session.exec(statement).all()
    return images
