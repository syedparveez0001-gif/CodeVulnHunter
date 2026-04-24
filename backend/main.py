import logging
import os
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from analysis import analyze_code
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO").upper())
logger = logging.getLogger(__name__)


def _allowed_origins() -> List[str]:
    configured_origins = os.getenv("ALLOWED_ORIGINS")
    if configured_origins:
        return [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    return ["http://localhost:5173", "http://127.0.0.1:5173"]


app = FastAPI(title="CodeVulnHunter")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    code: str

@app.post('/analyze')
async def analyze(req: AnalyzeRequest):
    code = req.code or ""
    if len(code.encode("utf-8")) > 100000:  # 100KB limit
        raise HTTPException(status_code=413, detail="Code too large")
    try:
        results = analyze_code(code)
        return {"ok": True, "results": results}
    except Exception:
        logger.exception("Code analysis failed")
        raise HTTPException(status_code=500, detail="Internal analysis error")

@app.get('/health')
async def health():
    return {"status": "ok"}
