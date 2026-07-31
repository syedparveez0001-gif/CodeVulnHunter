# CodeVulnHunter

AI-powered Python static analysis vulnerability scanner. Production-ready.

---

## Quickstart (Local Development)

```bash
# Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional, edit values
python3 seed_db.py     # create patterns DB
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (another terminal)
cd frontend
npm install
cp .env.example .env
npm run dev
```

---

## Run Tests & Linting

```bash
cd backend
pip install -r requirements.txt
ruff check .
mypy . --ignore-missing-imports || true
pytest -v
```

---

## Production Deployment

### Docker (recommended)

```bash
docker build -t codevulnhunter .
docker run -d --name cvh -p 8000:8000 \
  -e ALLOWED_ORIGINS=https://your-frontend.com \
  -e API_KEY=your-secret-key \
  -e LOG_LEVEL=INFO \
  -v "$(pwd)/data:/app" \
  codevulnhunter
```

### Without Docker (Render / Railway / Fly.io)

- **Runtime:** Python 3.11
- **Build:** `cd backend && pip install -r requirements.txt`
- **Start:** `python3 seed_db.py && uvicorn main:app --host 0.0.0.0 --port $PORT --limit-concurrency 10`
- **Env vars:** `ALLOWED_ORIGINS`, `API_KEY`, `LOG_LEVEL`

### Frontend (Vercel / Netlify)

- **Root:** `frontend`
- **Build:** `npm install && npm run build`
- **Publish:** `dist`
- **Env:** `VITE_API_BASE_URL=https://your-backend.com`

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ALLOWED_ORIGINS` | No | `http://localhost:5173` | Comma-separated CORS origins |
| `API_KEY` | No | (none) | If set, all `/analyze` and `/metrics` requests need `X-API-Key` header |
| `LOG_LEVEL` | No | `INFO` | Python log level |

---

## Architecture

```
User → React (Vite) → FastAPI (Uvicorn) → SQLite (patterns.db)
                                              ↓
                                      Analysis Engine
                                    (regex + AST matchers)
```

- **backend/** — FastAPI with auth, rate limiting, structured logging, health checks, Prometheus-style metrics
- **frontend/** — React 18 + Vite, error boundary, loading spinner, error states

---

## CI/CD

GitHub Actions runs on every push/PR to `main`:
- `ruff` linting
- `mypy` type checking
- `pytest` (unit + API tests)
- `npm run build` (frontend)
