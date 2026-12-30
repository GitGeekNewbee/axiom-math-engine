"""Unit tests for GZip compression middleware registration and behavior."""

import json

import pytest
from app.main import create_app
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from httpx import ASGITransport, AsyncClient


@pytest.mark.asyncio
async def test_gzip_middleware_compresses_large_json_response() -> None:
    """A >500-byte JSON response with Accept-Encoding: gzip is compressed and decodes cleanly."""
    application = create_app()
    expected_payload = {
        "status": "ok",
        "items": [{"index": i, "label": f"caps-node-{i:03d}"} for i in range(40)],
    }
    uncompressed_bytes = json.dumps(expected_payload).encode("utf-8")
    assert len(uncompressed_bytes) > 500

    @application.get("/__test/large-json")
    async def large_json() -> dict[str, object]:
        return expected_payload

    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get(
            "/__test/large-json",
            headers={"Accept-Encoding": "gzip"},
        )

    assert response.status_code == 200
    assert response.headers.get("content-encoding") == "gzip"
    vary_values = [v.strip().lower() for v in response.headers.get("vary", "").split(",")]
    assert "accept-encoding" in vary_values
    assert response.json() == expected_payload


@pytest.mark.asyncio
async def test_gzip_middleware_skips_small_response_and_preserves_cors_outer_layer() -> None:
    """Responses under 500 bytes are not gzipped, and CORSMiddleware remains outer to GZip."""
    application = create_app()

    # FastAPI/Starlette add_middleware prepends to user_middleware (index 0 is outermost).
    middleware_classes = [m.cls for m in application.user_middleware]
    assert CORSMiddleware in middleware_classes
    assert GZipMiddleware in middleware_classes
    assert middleware_classes.index(CORSMiddleware) < middleware_classes.index(GZipMiddleware)

    @application.get("/__test/small-json")
    async def small_json() -> dict[str, str]:
        return {"status": "ok"}

    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get(
            "/__test/small-json",
            headers={
                "Accept-Encoding": "gzip",
                "Origin": "http://localhost:3000",
            },
        )

    assert response.status_code == 200
    assert response.headers.get("content-encoding") is None
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"
    assert response.json() == {"status": "ok"}
