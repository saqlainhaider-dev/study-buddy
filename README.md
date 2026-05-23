# Study Buddy

AI-powered learning platform with document ingestion, RAG-powered chat, auto-generated assessments, and adaptive learning sessions.

**Repository:** https://github.com/saiftss/study-buddy

## Features

- **Document Upload** — Parse PDF/PPTX, chunk, embed, and store in Qdrant
- **Assessments** — Generate MCQ / short / long questions; LLM-as-judge grading
- **Topic Chat** — RAG-powered conversational tutor
- **Adaptive Learning** — LangGraph stateful learning agent
- **Dashboard** — Progress tracking, weak topics, scores

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | FastAPI 0.111, Python 3.11          |
| Database   | PostgreSQL + async SQLAlchemy       |
| Vector DB  | Qdrant                              |
| LLM / RAG  | LangChain, LangGraph, LangSmith     |
| Frontend   | React 18 + Vite                     |

## Project Structure

```
studybuddy/
├── backend/          # FastAPI application
├── frontend/         # React + Vite UI
├── docker-compose.yml
└── .env.example
```

## Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/saiftss/study-buddy.git
cd study-buddy
cp .env.example .env
# Edit .env with your OPENAI_API_KEY and optional LangSmith keys
```

### 2. Start infrastructure (PostgreSQL + Qdrant + backend)

```bash
docker compose up -d
```

### 3. Verify health

```bash
curl http://localhost:8000/health
# {"status":"ok","qdrant":"connected"}
```

### 4. Run frontend (dev)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Local Backend (without Docker)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Requires PostgreSQL and Qdrant running locally (see `.env.example`).

## API Endpoints

| Method | Path                              | Description              |
|--------|-----------------------------------|--------------------------|
| GET    | `/health`                         | Health + Qdrant status   |
| POST   | `/api/documents/upload`           | Upload document          |
| GET    | `/api/documents/`                 | List documents           |
| POST   | `/api/assessments/generate`        | Generate assessment      |
| POST   | `/api/assessments/{id}/attempt`   | Submit attempt           |
| POST   | `/api/chat/`                      | Topic chatbot            |
| POST   | `/api/learning/session`           | Adaptive learning step   |

All feature endpoints return placeholder `200` responses until implemented.

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

- `DATABASE_URL` — async PostgreSQL connection string
- `QDRANT_HOST` / `QDRANT_PORT` — Qdrant vector store
- `OPENAI_API_KEY` — LLM provider
- `LANGSMITH_TRACING` / `LANGSMITH_API_KEY` — LangSmith observability

## License

MIT
