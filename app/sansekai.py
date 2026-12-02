import asyncio
from enum import StrEnum

import httpx

from app.errors import APIError


class Catalog(StrEnum):
    DRAMABOX = "dramabox"
    REELSHORT = "reelshort"
    MELOLO = "melolo"
    PINEDRAMA = "pinedrama"


BROWSE_POSITION = {
    Catalog.DRAMABOX: ("page", 1),
    Catalog.REELSHORT: ("page", 1),
    Catalog.MELOLO: ("offset", 0),
    Catalog.PINEDRAMA: ("cursor", "0"),
}

DETAIL = {
    Catalog.DRAMABOX: ("details", "bookId"),
    Catalog.REELSHORT: ("details", "bookId"),
    Catalog.MELOLO: ("detail", "book_id"),
    Catalog.PINEDRAMA: ("detail", "collection_id"),
}


class SansekaiClient:
    def __init__(self, client: httpx.AsyncClient, api_key: str):
        self._client = client
        self._api_key = api_key

    async def browse(self, catalog: Catalog, position: int | str | None = None, lang: str = "id"):
        parameter, initial = BROWSE_POSITION[catalog]
        return await self._get(
            catalog, "foryou", lang=lang, **{parameter: initial if position is None else position}
        )

    async def search(self, catalog: Catalog, query: str, lang: str = "id"):
        return await self._get(catalog, "search", query=query, lang=lang)

    async def detail(self, catalog: Catalog, title_id: str, lang: str = "id"):
        operation, parameter = DETAIL[catalog]
        return await self._get(catalog, operation, lang=lang, **{parameter: title_id})

    async def dramabox_episodes(self, book_id: str):
        return await self._get(Catalog.DRAMABOX, "get-allepisode", protected=True, bookId=book_id)

    async def melolo_episode(self, video_id: str):
        return await self._get(Catalog.MELOLO, "get-episode", protected=True, videoId=video_id)

    async def numbered_episode(
        self, catalog: Catalog, title_id: str, number: int, lang: str = "id"
    ):
        if catalog not in (Catalog.REELSHORT, Catalog.PINEDRAMA):
            raise ValueError("Numbered playback supports ReelShort and PineDrama")
        _, parameter = DETAIL[catalog]
        return await self._get(
            catalog, "get-episode", protected=True, episodeNumber=number, lang=lang,
            **{parameter: title_id},
        )

    async def _get(self, catalog: Catalog, operation: str, *, protected: bool = False, **params):
        if protected:
            if not self._api_key:
                raise APIError(503, "UPSTREAM_UNAVAILABLE", "Sansekai playback is not configured")
            params["apikey"] = self._api_key
        source = Catalog(catalog)
        try:
            async with asyncio.timeout(3):
                response = await self._client.get(f"{source.value}/{operation}", params=params)
            if response.status_code == 404:
                raise APIError(404, "NOT_FOUND", "Resource not found")
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                headers = {"Retry-After": retry_after} if retry_after else None
                raise APIError(503, "UPSTREAM_UNAVAILABLE", "Sansekai is rate limited", headers)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, (dict, list)) or (
                isinstance(payload, dict) and (payload.get("error") or payload.get("success") is False)
            ):
                raise ValueError("Unexpected upstream response")
            return payload
        except (httpx.HTTPError, TimeoutError, ValueError):
            raise APIError(503, "UPSTREAM_UNAVAILABLE", "Sansekai request failed") from None
