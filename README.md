# SayItOnce

> Say it once. We'll take it from there.

Voice AI claims hotline for residential water-damage claims. Start a claim on the web, call the hotline, and the voice agent continues from where you left off — no repeating.

**Hackathon:** Twilio Voice AI Hackathon — Track 1: The Voice AI Agent  
**Deadline:** 2027-01-25

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL
- Twilio account (upgraded — free trial does not include Conversation Relay)

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # fill in credentials
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Environment variables

See `backend/.env.example` for required configuration.

## Architecture

- **Frontend:** Next.js / React / TypeScript
- **Backend:** Python 3.11+ / FastAPI / PostgreSQL / Alembic
- **Voice:** Twilio Conversation Relay
- **Storage:** S3-compatible (photos), PostgreSQL (application state)
