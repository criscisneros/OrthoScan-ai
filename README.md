# HealthScan AI (Full-stack Demo)

This repository is a demo full-stack project: **FastAPI backend + React frontend** for uploading and analyzing medical images with optional OpenAI integration.
It is intentionally lightweight and includes a local fallback so forks can run it without API keys or cloud setup.

## Quickstart (macOS / Linux)
### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# (optionally edit .env to add OPENAI_API_KEY)
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

Open `http://localhost:3000` and `http://127.0.0.1:8000/docs`

## Notes
- Default storage uses local `backend/uploads/` and SQLite for easy forking.
- To enable OpenAI, set `OPENAI_API_KEY` in `.env` and restart the backend.
- To move to PostgreSQL, update `DATABASE_URL` in `.env`.
- This is a demo; do not use with real patient data without proper compliance measures.
