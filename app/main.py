import json
import os
from contextlib import asynccontextmanager
from hmac import compare_digest
from typing import Annotated
from uuid import uuid4

import httpx
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis

from app.anichin import AnichinClient
from app.errors import APIError
from app.sansekai import SansekaiClient
from app.tmdb import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    tokens = json.loads(os.getenv("SANXNN_APP_TOKENS", "{}"))
    if not isinstance(tokens, dict) or any(
        not isinstance(token, str) or not token for token in tokens.values()
    ):
        raise ValueError("SANXNN_APP_TOKENS must map application names to non-empty tokens")
    app.state.tokens = tokens
    app.state.tmdb_token = os.getenv("TMDB_ACCESS_TOKEN", "")
    app.state.tmdb_api_key = os.getenv("TMDB_API_KEY", "")
    redis_url = os.getenv("REDIS_URL")
    app.state.redis = (
        Redis.from_url(redis_url, socket_timeout=0.5, socket_connect_timeout=0.5)
        if redis_url else None
    )
    async with httpx.AsyncClient(
        base_url="https://api.themoviedb.org/3/",
        timeout=3.0,
        limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
    ) as client, httpx.AsyncClient(
        base_url="https://api.anichin.bio/",
        timeout=3.0,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
    ) as anichin_http, httpx.AsyncClient(
        base_url="https://api.sansekai.my.id/api/",
        timeout=3.0,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
    ) as sansekai_http:
        app.state.tmdb = client
        app.state.anichin = AnichinClient(anichin_http, os.getenv("ANICHIN_API_KEY", ""))
        app.state.sansekai = SansekaiClient(sansekai_http, os.getenv("SANSEKAI_API_KEY", ""))
        try:
            yield
        finally:
            if app.state.redis:
                await app.state.redis.aclose()


app = FastAPI(title="OpenAPI Sanxnn", version="0.1.0", lifespan=lifespan)
bearer = HTTPBearer(auto_error=False)


@app.middleware("http")
async def request_id(request: Request, call_next):
    request.state.request_id = uuid4().hex
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


@app.exception_handler(APIError)
async def api_error(request: Request, error: APIError):
    return JSONResponse(
        {"error": {"code": error.code, "message": error.message},
         "request_id": request.state.request_id},
        status_code=error.status,
        headers=error.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    return await api_error(request, APIError(422, "VALIDATION_ERROR", "Invalid request parameters"))


async def authenticate(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    if credentials and any(
        compare_digest(credentials.credentials.encode(), token.encode())
        for token in request.app.state.tokens.values()
    ):
        return
    raise APIError(401, "UNAUTHORIZED", "Invalid application token", {"WWW-Authenticate": "Bearer"})


@app.get("/health/live")
async def live():
    return {"status": "ok"}


@app.get("/health/ready")
async def ready(request: Request):
    configured = bool(request.app.state.tokens
        and (request.app.state.tmdb_token or request.app.state.tmdb_api_key))
    return JSONResponse(
        {"status": "ready" if configured else "configuration_required"},
        status_code=200 if configured else 503,
    )


app.include_router(router, prefix="/v1", dependencies=[Depends(authenticate)])
