# Last Broadcast — Bhopal: Voices Across Time

A digital historical archive for Bhopal. The repository is a monorepo with a Next.js frontend and FastAPI backend. Render is the only hosting and infrastructure provider. The only external AI APIs are ElevenLabs for transcription and speech, and Hugging Face Inference Providers for open-weight chat models. Embeddings run locally in the backend with Sentence Transformers.

## Architecture

- **Render Web Service:** Next.js application.
- **Render Web Service:** FastAPI API, database migrations, provider adapters, local embeddings, and audio files on its attached Persistent Disk.
- **Render PostgreSQL:** relational data and pgvector embeddings.
- **Render Key Value / worker:** not provisioned for the MVP. Use FastAPI background tasks for short jobs; add Render Key Value and a worker only if observed processing needs require durable queues.
- **Provider boundary:** Hugging Face and ElevenLabs clients live in backend service adapters. Credentials are server-only. No external embedding API is used.
- **Media boundary:** the FastAPI service reads and writes `/var/data/media`. The frontend does not access the disk and no cross-service disk sharing is assumed.

The Render Blueprint is in `render.yaml`. The database migration enables pgvector and seeds the five initial collection records. The seed descriptions are editorial placeholders; historical stories must cite reviewed sources before publication.

## Run locally

Requires Docker Desktop and Node.js 20+ for local development (the container services use Node 20 and Python 3.12). From the repository root:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open <http://localhost:3000>. The API is at <http://localhost:8000>, with docs at <http://localhost:8000/docs>. Compose starts PostgreSQL with pgvector, the API, and the frontend; the API runs Alembic migrations at startup. To use AI features later, add the relevant credentials to the ignored `.env` file. They are not needed for the scaffold.

For direct API development, create and activate a Python virtual environment inside `backend`, install `requirements.txt`, set `DATABASE_URL` and `MEDIA_ROOT`, then run `alembic upgrade head` followed by `uvicorn app.main:app --reload`.

## Deploy to Render

1. Push this repository to a Git provider connected to Render and create a Blueprint from its root `render.yaml`. This provisions both the frontend and API; deploying only the frontend service does not connect it to the backend.
2. Render provisions two web services and one PostgreSQL database. Add `HF_TOKEN` and `ELEVENLABS_API_KEY` in the backend service environment when those features are enabled.
3. The Blueprint links the frontend's runtime `API_URL` to the API service host. If creating services manually instead, set the frontend's `API_URL` to the API's HTTPS origin and set the API's `FRONTEND_ORIGIN` to the frontend's HTTPS origin (including any custom domains).
4. The API web service needs a paid instance for its Persistent Disk. The disk is mounted at `/var/data`, with media at `/var/data/media` and the Hugging Face model cache at `/var/data/huggingface`.
5. Verify `/health`, the collections routes, database migration logs, and API access from the deployed frontend.

Render-specific constraints: service files outside the mounted disk are ephemeral; only the FastAPI service owns this disk; scaling the API to multiple instances does not make local media shared. Keep the API as a single instance for this MVP, or move to an approved shared storage design only after revisiting the architecture. The embedding model is downloaded and executed by the backend, which needs enough memory and CPU for model load and inference. First use can be slower while model weights are downloaded; the cache persists on the API disk.

## Configuration

`.env.example` lists the permitted settings. Never put provider keys in the frontend or commit `.env`. `DATABASE_URL` accepts Render's PostgreSQL URL and is normalized for SQLAlchemy. `HF_TOKEN`/`HF_MODEL` configure Hugging Face chat. `ELEVENLABS_API_KEY` configures speech features. `EMBEDDING_MODEL` selects the local sentence-transformers model (`intfloat/multilingual-e5-small` by default). `MEDIA_ROOT` selects the FastAPI-owned local media directory.

## Phase 1 checks

- `GET /health` returns `{"status":"ok"}`.
- After migrations, `GET /api/v1/collections` returns five persisted collections and an unknown slug returns 404.
- The home page renders at desktop and mobile widths.
- `.env`, model/cache files, generated media, local databases, and build artifacts are ignored by Git.
- No frontend bundle contains provider credentials; the provider adapters are only in `backend/app/services`.


## Historical source ingestion

Place one `.md` file per reviewed source in `data/sources/`. Each file starts with YAML front matter containing `title`, `url`, `city`, and `source_type`, followed by the source text:

```markdown
---
title: Example source title
url: https://example.org/source
city: bhopal
source_type: historical_document
---

Source text goes here.
```

After starting Compose (which runs migrations), ingest the directory with `docker compose exec api python -m app.ingest`. Ingestion uses the configured E5 tokenizer, stores chunks of at most 400 tokens with 50 token overlap, and prefixes stored passage text with `passage: `. A source is identified by its city and URL; reruns update its chunks without creating duplicate source or chunk rows. Compose mounts `./data` read-only at `/app/data` in the API container.
