from sqlmodel import SQLModel, create_engine, Session
from app.core.config import settings

DATABASE_URL = settings.DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})

def init_db():
    from app.models import User, MedicalImage
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
