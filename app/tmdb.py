import asyncio
import json
from typing import Annotated, Literal

import httpx
from fastapi import APIRouter, Path, Query, Request
from pydantic import BaseModel, ValidationError
from redis.exceptions import RedisError

from app.errors import APIError

router = APIRouter(tags=["TMDB"])
Media = Literal["movie", "tv"]
Window = Literal["day", "week"]
PageNumber = Annotated[int, Query(ge=1, le=500)]
Identifier = Annotated[int, Path(gt=0)]
Sort = Literal["popularity.desc", "popularity.asc", "vote_average.desc"]


class Summary(BaseModel):
    id: int
    media_type: Media
    title: str
    overview: str = ""
    release_date: str | None = None
    poster_url: str | None = None
    backdrop_url: str | None = None


class Page(BaseModel):
    items: list[Summary]
    page: int
    has_next: bool


class Details(Summary):
    genre_ids: list[int]


class Episode(BaseModel):
    id: int
    episode_number: int
    title: str
    overview: str
    air_date: str | None


class Season(BaseModel):
    id: int
    season_number: int
    title: str
    episodes: list[Episode]


class Genre(BaseModel):
    id: int
    name: str


class Credit(BaseModel):
    id: int
    name: str
    role: str | None = None


class Credits(BaseModel):
    cast: list[Credit]
    crew: list[Credit]


class Video(BaseModel):
    id: str
    name: str
    site: str
    key: str
    type: str


async def fetch(request: Request, path: str, ttl: int, **params):
    state = request.app.state
    if not (state.tmdb_token or state.tmdb_api_key):
        raise APIError(503, "UPSTREAM_UNAVAILABLE", "TMDB is not configured")
    key = f"v1:tmdb:{path}:{json.dumps(params, sort_keys=True)}"
    if state.redis is not None:
        try:
            cached = await state.redis.get(key)
            if cached is not None:
                payload = json.loads(cached)
                if isinstance(payload, dict):
                    return payload
        except (RedisError, ValueError):
            pass
    headers = {}
    if state.tmdb_token:
        headers["Authorization"] = f"Bearer {state.tmdb_token}"
    else:
        params = {**params, "api_key": state.tmdb_api_key}
    try:
        async with asyncio.timeout(3):
            response = await state.tmdb.get(
                path, params=params, headers=headers
            )
        if response.status_code == 404:
            raise APIError(404, "NOT_FOUND", "Resource not found")
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            headers = {"Retry-After": retry_after} if retry_after else None
            raise APIError(503, "UPSTREAM_UNAVAILABLE", "TMDB is rate limited", headers)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected upstream JSON object")
    except (httpx.HTTPError, TimeoutError, ValueError):
        raise APIError(503, "UPSTREAM_UNAVAILABLE", "TMDB request failed") from None
    # Cache only after the operation validates the upstream payload.
    request.state.cache_writes.append((key, ttl, data))
    return data


class ValidatedRoute:
    """Validate a response before persisting any cache writes for its operation."""

    @staticmethod
    async def run(request, operation):
        request.state.cache_writes = []
        try:
            result = await operation
        except (KeyError, TypeError, ValueError, ValidationError) as exc:
            raise APIError(503, "UPSTREAM_UNAVAILABLE", "Invalid TMDB response") from exc
        redis = request.app.state.redis
        if redis is not None:
            for key, ttl, data in request.state.cache_writes:
                try:
                    await redis.set(key, json.dumps(data), ex=ttl)
                except RedisError:
                    break
        return result


async def image_base(request):
    data = await fetch(request, "configuration", 86400)
    images = data["images"]
    return images["secure_base_url"]


def summary(item, media, base):
    return Summary(
        id=item["id"],
        media_type=media,
        title=item["title" if media == "movie" else "name"],
        overview=item.get("overview") or "",
        release_date=item.get("release_date" if media == "movie" else "first_air_date") or None,
        poster_url=f"{base}w500{item['poster_path']}" if item.get("poster_path") else None,
        backdrop_url=f"{base}w780{item['backdrop_path']}" if item.get("backdrop_path") else None,
    )


async def listing(request, path, media, **params):
    data = await fetch(request, path, 300, **params)
    base = await image_base(request)
    results = data["results"]
    if not isinstance(results, list):
        raise ValueError("Expected TMDB result list")
    items = []
    for item in results:
        if not isinstance(item, dict):
            raise ValueError("Expected TMDB result object")
        actual_media = media or item.get("media_type")
        if actual_media in ("movie", "tv"):
            items.append(summary(item, actual_media, base))
    page = data["page"]
    return Page(items=items, page=page, has_next=page < min(data["total_pages"], 500))


async def detail(request, media, identifier):
    data = await fetch(request, f"{media}/{identifier}", 1800)
    item = summary(data, media, await image_base(request))
    return Details(**item.model_dump(), genre_ids=[genre["id"] for genre in data["genres"]])


@router.get("/movies/trending")
async def trending_movies(request: Request, window: Window = "week", page: PageNumber = 1) -> Page:
    return await ValidatedRoute.run(request, listing(request, f"trending/movie/{window}", "movie", page=page))


@router.get("/tv/trending")
async def trending_tv(request: Request, window: Window = "week", page: PageNumber = 1) -> Page:
    return await ValidatedRoute.run(request, listing(request, f"trending/tv/{window}", "tv", page=page))


async def discover(request, media, page, genre, sort):
    params = {"page": page, "sort_by": sort}
    if genre is not None:
        params["with_genres"] = genre
    return await ValidatedRoute.run(request, listing(request, f"discover/{media}", media, **params))


@router.get("/movies")
async def movies(request: Request, page: PageNumber = 1, genre: Annotated[int | None, Query(gt=0)] = None, sort: Sort = "popularity.desc") -> Page:
    return await discover(request, "movie", page, genre, sort)


@router.get("/tv")
async def television(request: Request, page: PageNumber = 1, genre: Annotated[int | None, Query(gt=0)] = None, sort: Sort = "popularity.desc") -> Page:
    return await discover(request, "tv", page, genre, sort)


@router.get("/search")
async def search(request: Request, q: Annotated[str, Query(min_length=1, max_length=200)], type: Literal["movie", "tv", "all"] = "all", page: PageNumber = 1) -> Page:
    path = "search/multi" if type == "all" else f"search/{type}"
    return await ValidatedRoute.run(
        request, listing(request, path, None if type == "all" else type, query=q, page=page)
    )


@router.get("/movies/{id}")
async def movie_details(request: Request, id: Identifier) -> Details:
    return await ValidatedRoute.run(request, detail(request, "movie", id))


@router.get("/tv/{id}")
async def tv_details(request: Request, id: Identifier) -> Details:
    return await ValidatedRoute.run(request, detail(request, "tv", id))


async def season_details(request, identifier, season_number):
    data = await fetch(request, f"tv/{identifier}/season/{season_number}", 1800)
    return Season(
        id=data["id"], season_number=data["season_number"], title=data["name"],
        episodes=[
            Episode(id=item["id"], episode_number=item["episode_number"], title=item["name"],
                    overview=item.get("overview") or "", air_date=item.get("air_date"))
            for item in data["episodes"]
        ],
    )


@router.get("/tv/{id}/seasons/{season_number}")
async def season(request: Request, id: Identifier, season_number: Annotated[int, Path(ge=0)]) -> Season:
    return await ValidatedRoute.run(request, season_details(request, id, season_number))


async def genre_list(request, media):
    data = await fetch(request, f"genre/{media}/list", 86400)
    return [Genre.model_validate(item) for item in data["genres"]]


@router.get("/genres")
async def genres(request: Request, type: Media) -> list[Genre]:
    return await ValidatedRoute.run(request, genre_list(request, type))


async def credit_list(request, media, identifier):
    data = await fetch(request, f"{media}/{identifier}/credits", 1800)
    return Credits(
        cast=[Credit(id=item["id"], name=item["name"], role=item.get("character")) for item in data["cast"]],
        crew=[Credit(id=item["id"], name=item["name"], role=item.get("job")) for item in data["crew"]],
    )


async def video_list(request, media, identifier):
    data = await fetch(request, f"{media}/{identifier}/videos", 1800)
    return [Video.model_validate(item) for item in data["results"]]


@router.get("/movies/{id}/credits")
async def movie_credits(request: Request, id: Identifier) -> Credits:
    return await ValidatedRoute.run(request, credit_list(request, "movie", id))


@router.get("/tv/{id}/credits")
async def tv_credits(request: Request, id: Identifier) -> Credits:
    return await ValidatedRoute.run(request, credit_list(request, "tv", id))


@router.get("/movies/{id}/videos")
async def movie_videos(request: Request, id: Identifier) -> list[Video]:
    return await ValidatedRoute.run(request, video_list(request, "movie", id))


@router.get("/tv/{id}/videos")
async def tv_videos(request: Request, id: Identifier) -> list[Video]:
    return await ValidatedRoute.run(request, video_list(request, "tv", id))
