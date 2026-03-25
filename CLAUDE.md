# Project Contract

## Communication
- Keep responses short and direct.
- Lead with the answer or action.
- When referencing code, include file paths.

## Run And Test
- Backend venv: `/Users/gaojunjie/docmind-cn/.venv`
- Start backend: `cd /Users/gaojunjie/docmind-cn/backend && PYTHONPATH=/Users/gaojunjie/docmind-cn/backend /Users/gaojunjie/docmind-cn/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000`
- Start frontend: `cd /Users/gaojunjie/docmind-cn/frontend && npm run dev -- --host 127.0.0.1 --port 5173`
- Backend tests: `cd /Users/gaojunjie/docmind-cn/backend && PYTHONPATH=/Users/gaojunjie/docmind-cn/backend /Users/gaojunjie/docmind-cn/.venv/bin/python -m pytest`

## Architecture Boundaries
- Frontend: Vue 3 + Vite + Element Plus in `frontend/`
- Backend: FastAPI in `backend/app/`
- Metadata: SQLite
- Vector store: Chroma
- Runtime API settings persist in `backend/storage/config/settings.json`

## Important Project Rules
- Upload processing is asynchronous. Uploaded documents should move through `processing` to `indexed` or `failed`.
- The documents list is the source of truth for `status`, `progress`, `current_step`, and `error_message`.
- If embedding configuration changes, existing indexed documents may need to be re-uploaded or re-indexed.
- Frontend settings page should not overwrite saved API keys with blank values.

## Safety Rails
### NEVER
- Do not commit secrets, API keys, or local settings files.
- Do not assume old vector indexes remain valid after changing embedding provider/model/dimensions.
- Do not remove async progress fields without updating the frontend polling UI.

### ALWAYS
- Run relevant pytest checks before claiming backend fixes are complete.
- Verify `/api/v1/settings`, `/api/v1/documents`, and `/api/v1/health` when changing core app flow.
- Keep new automation lightweight; prefer single-process/local solutions over Redis/Celery unless explicitly requested.

## Compact Instructions
When compressing, preserve:
1. Current architecture decisions
2. Runtime configuration behavior (`.env` vs `settings.json`)
3. Document processing state model (`status/progress/current_step`)
4. Embedding provider assumptions and reindex requirements
5. Verification results and open bugs
