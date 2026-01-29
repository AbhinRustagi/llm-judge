# LLM Judge

An evaluation platform that uses LLMs to score question-answer pairs against custom criteria. Supports multiple providers (OpenAI, Anthropic, Google, DeepSeek) and includes lightweight safety checks for adversarial patterns and bias.

## Structure

- `backend/` — FastAPI API server
- `frontend/` — Next.js web interface

## Setup

```bash
cp .env.example .env
# Add your API keys to .env
```

### Backend

```bash
cd backend
pip install -e .
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```
