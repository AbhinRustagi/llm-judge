# LLM Judge

An evaluation platform that uses LLMs to score question-answer pairs against custom criteria. Supports multiple providers (OpenAI, Anthropic, Google, DeepSeek) and includes lightweight safety checks for adversarial patterns and bias.

## Structure

- `backend/` — FastAPI API server
- `frontend/` — Next.js web interface with BFF proxy layer

## Quick Start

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

The frontend proxies all `/api/*` requests to the backend via Next.js API routes.

## Supported Models

| Model | Provider |
|-------|----------|
| GPT-4o | OpenAI |
| GPT-4o Mini | OpenAI |
| Claude Sonnet 4 | Anthropic |
| Gemini 2.0 Flash | Google |
| Gemini 2.5 Pro | Google |
| DeepSeek Chat V3 | DeepSeek |
| DeepSeek Reasoner R1 | DeepSeek |

## Deployment

### Docker

```bash
docker build -t llm-judge .
docker run -p 8080:8080 --env-file .env llm-judge
```

### Google Cloud Run

```bash
# Build and push image
gcloud builds submit --tag gcr.io/PROJECT_ID/llm-judge

# Deploy
gcloud run services replace cloudrun.yaml --region us-central1
```

Create secrets in Secret Manager for each API key before deploying.

### Amazon Fargate

```bash
# Build and push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com
docker tag llm-judge:latest ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/llm-judge:latest
docker push ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/llm-judge:latest

# Register task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

Create secrets in Secrets Manager for each API key before deploying. Update the ARNs in `task-definition.json`.
