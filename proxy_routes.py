"""
Generic CORS proxy.

Forwards requests from the browser frontend to a configurable upstream API,
bypassing the browser's cross-origin (CORS) restriction. This is handy when a
frontend widget needs to call a third-party HTTP API that does not itself send
permissive CORS headers.

Set the upstream base URL via the PROXY_UPSTREAM_URL environment variable, e.g.:

    PROXY_UPSTREAM_URL=https://api.example.com

A request to `/api-proxy/foo/bar?x=1` is then forwarded to
`https://api.example.com/foo/bar?x=1`. If PROXY_UPSTREAM_URL is not set, the
proxy returns 503 so the rest of the app keeps working.
"""

import os
import httpx
from fastapi import APIRouter, Request
from fastapi.responses import Response

proxy_router = APIRouter(prefix="/api-proxy")

# Upstream base URL is configuration, never hardcoded. No default on purpose.
UPSTREAM_BASE = os.getenv("PROXY_UPSTREAM_URL", "").rstrip("/")

SKIP_HEADERS = {"host", "content-length", "transfer-encoding", "connection"}


@proxy_router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"])
async def cors_proxy(path: str, request: Request):
    if not UPSTREAM_BASE:
        return Response(
            content='{"error": "PROXY_UPSTREAM_URL is not configured"}',
            status_code=503,
            media_type="application/json",
        )

    target_url = f"{UPSTREAM_BASE}/{path}"
    if request.url.query:
        target_url += f"?{request.url.query}"

    headers = {k: v for k, v in request.headers.items() if k.lower() not in SKIP_HEADERS}
    body = await request.body()

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            follow_redirects=True,
        )

    proxy_headers = {
        k: v for k, v in response.headers.items()
        if k.lower() not in {"transfer-encoding", "connection"}
    }

    return Response(
        content=response.content,
        status_code=response.status_code,
        headers=proxy_headers,
        media_type=response.headers.get("content-type"),
    )
