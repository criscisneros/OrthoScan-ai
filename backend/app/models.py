from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str
    email: str
    hashed_password: str
    role: str = Field(default="patient")  # patient or clinician

class MedicalImage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    filename: str
    url: str
    owner_id: int
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    prediction: Optional[str] = None
    confidence: Optional[float] = None
    summary: Optional[str] = None
