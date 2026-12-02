import asyncio
from enum import StrEnum

import httpx

from app.errors import APIError


class Catalog(StrEnum):
    MELOLO = "melolo"
    DRAMABOX = "dramabox"
    REELSHORT = "reelshort"


class AnichinClient:
    def __init__(self, client: httpx.AsyncClient, api_key: str):
        self._client = client
        self._api_key = api_key

    async def browse(self, catalog: Catalog, page: int = 1):
        return await self._get(catalog, "foryou", page=page)

    async def search(self, catalog: Catalog, query: str):
        return await self._get(catalog, "search", query=query)

    async def detail(self, catalog: Catalog, title_id: str):
        return await self._get(catalog, "detail", id=title_id)

    async def episode(self, catalog: Catalog, title_id: str, episode_number: int):
        return await self._get(catalog, "episode", id=title_id, ep=episode_number)

    async def _get(self, catalog: Catalog, operation: str, **params):
        if not self._api_key:
            raise APIError(503, "UPSTREAM_UNAVAILABLE", "Anichin is not configured")
        source = Catalog(catalog)
        try:
            async with asyncio.timeout(3):
                response = await self._client.get(
                    f"{source.value}/{operation}",
                    params=params,
                    headers={"X-API-Key": self._api_key, "User-Agent": "Mozilla/5.0"},
                )
            if response.status_code == 404:
                raise APIError(404, "NOT_FOUND", "Resource not found")
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                headers = {"Retry-After": retry_after} if retry_after else None
                raise APIError(503, "UPSTREAM_UNAVAILABLE", "Anichin is rate limited", headers)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, (dict, list)) or (
                isinstance(payload, dict) and payload.get("error")
            ):
                raise ValueError("Unexpected upstream response")
            return payload
        except (httpx.HTTPError, TimeoutError, ValueError):
            raise APIError(503, "UPSTREAM_UNAVAILABLE", "Anichin request failed") from None
