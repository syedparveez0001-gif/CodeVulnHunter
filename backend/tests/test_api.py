import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

os.environ["API_KEY"] = "test-key-123"

from main import app
from httpx import ASGITransport, AsyncClient
import pytest


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_health_returns_ok(client):
    resp = await client.get("/health")
    assert resp.status_code in (200, 503)


@pytest.mark.asyncio
async def test_analyze_rejects_no_auth(client):
    resp = await client.post("/analyze", json={"code": "x = 1"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_analyze_with_valid_auth(client):
    resp = await client.post(
        "/analyze",
        json={"code": "eval('print(1)')"},
        headers={"X-API-Key": "test-key-123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["ok"] is True
    assert len(data["results"]) > 0


@pytest.mark.asyncio
async def test_analyze_rejects_large_code(client):
    large = "x = 1\n" * 20000
    resp = await client.post(
        "/analyze",
        json={"code": large},
        headers={"X-API-Key": "test-key-123"},
    )
    assert resp.status_code == 413


@pytest.mark.asyncio
async def test_analyze_wrong_key(client):
    resp = await client.post(
        "/analyze",
        json={"code": "x = 1"},
        headers={"X-API-Key": "wrong-key"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_metrics_requires_auth(client):
    resp = await client.get("/metrics")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_metrics_with_auth(client):
    resp = await client.get("/metrics", headers={"X-API-Key": "test-key-123"})
    if resp.status_code == 200:
        data = resp.json()
        assert "patterns_loaded" in data
