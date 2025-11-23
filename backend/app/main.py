from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.db.database import init_db
from app.routes import auth, images, clinician, reports
from app.core.config import settings
import os

app = FastAPI(title="HealthScan API")

# Init DB (create tables)
init_db()

# Serve local uploads at /static
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.UPLOAD_DIR), name="static" )

origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(images.router)
app.include_router(clinician.router)
app.include_router(reports.router)

@app.get("/")
def root():
    return {"message": "HealthScan API running"}
