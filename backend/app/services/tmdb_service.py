"""Optional TMDB poster enrichment with in-memory caching and zero-latency offline fallback."""

from __future__ import annotations

from typing import Dict, Optional
import httpx

from app.config import get_settings

_POSTER_CACHE: Dict[str, Optional[str]] = {}


async def fetch_tmdb_poster_url(title: str, year: int) -> Optional[str]:
    settings = get_settings()
    if not settings.tmdb_api_key:
        return None

    cache_key = f"{title}:{year}"
    if cache_key in _POSTER_CACHE:
        return _POSTER_CACHE[cache_key]

    url = "https://api.themoviedb.org/3/search/movie"
    params = {"api_key": settings.tmdb_api_key, "query": title, "year": year}
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            results = resp.json().get("results") or []
            if results and results[0].get("poster_path"):
                poster_url = f"https://image.tmdb.org/t/p/w500{results[0]['poster_path']}"
                _POSTER_CACHE[cache_key] = poster_url
                return poster_url
    except Exception:
        pass

    _POSTER_CACHE[cache_key] = None
    return None
