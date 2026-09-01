import logging
import os
import time

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from analysis import DB_PATH, _load_patterns_from_db, analyze_code

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format='{"time":"%(asctime)s","name":"%(name)s","level":"%(levelname)s","message":"%(message)s"}',
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)

API_KEY = os.getenv("API_KEY", "")


def _allowed_origins() -> list[str]:
    configured_origins = os.getenv("ALLOWED_ORIGINS")
    if configured_origins:
        return [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    return ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "http://127.0.0.1:3000"]


app = FastAPI(title="CodeVulnHunter", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-API-Key"],
)


async def verify_auth(request: Request):
    if API_KEY:
        key = request.headers.get("X-API-Key", "")
        if key != API_KEY:
            raise HTTPException(status_code=401, detail="Invalid or missing API key")


class AnalyzeRequest(BaseModel):
    code: str


@app.get("/health")
async def health():
    try:
        patterns = _load_patterns_from_db()
        db_ok = os.path.exists(DB_PATH) and len(patterns) > 0
    except Exception:
        db_ok = False
    if db_ok:
        return {"status": "ok"}
    return JSONResponse(status_code=503, content={"status": "degraded", "detail": "database unavailable"})


@app.post("/analyze", dependencies=[Depends(verify_auth)])
async def analyze(req: AnalyzeRequest):
    code = req.code or ""
    if len(code.encode("utf-8")) > 100000:
        raise HTTPException(status_code=413, detail="Code too large")
    start = time.monotonic()
    try:
        results = analyze_code(code)
        elapsed = time.monotonic() - start
        logger.info(
            "Analysis completed",
            extra={"size": len(code), "results": len(results), "elapsed": round(elapsed, 3)},
        )
        return {"ok": True, "results": results}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Code analysis failed")
        raise HTTPException(status_code=500, detail="Internal analysis error")


@app.get("/metrics", dependencies=[Depends(verify_auth)])
async def metrics():
    try:
        patterns = _load_patterns_from_db()
        patterns_count = len(patterns)
    except Exception:
        patterns_count = 0
    return {
        "patterns_loaded": patterns_count,
        "db_path": DB_PATH,
        "db_exists": os.path.exists(DB_PATH),
    }
