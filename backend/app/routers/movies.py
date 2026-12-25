"""Movie catalog, search, genres, and item-to-item similarity routes."""

from typing import Dict, List, Optional, Set
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Rating, User, WatchlistItem
from app.ml.dataset import MovieRecord
from app.ml.recommender import HybridRecommender, get_recommender
from app.schemas.movie import MovieOut, RecommendationOut
from app.services.auth_service import get_optional_user
from app.services.tmdb_service import fetch_tmdb_poster_url

router = APIRouter(prefix="/api/movies", tags=["movies"])


def _user_context(db: Session, user: Optional[User]) -> tuple[Dict[int, float], Set[int]]:
    if user is None:
        return {}, set()
    ratings = {
        r.movie_id: r.rating
        for r in db.query(Rating).filter(Rating.user_id == user.id).all()
    }
    watchlist = {
        w.movie_id
        for w in db.query(WatchlistItem).filter(WatchlistItem.user_id == user.id).all()
    }
    return ratings, watchlist


async def to_movie_out(
    movie: MovieRecord,
    user_ratings: Dict[int, float],
    watchlist_ids: Set[int],
) -> MovieOut:
    poster_url = await fetch_tmdb_poster_url(movie.title, movie.year)
    return MovieOut(
        id=movie.id,
        title=movie.title,
        year=movie.year,
        genres=movie.genres,
        director=movie.director,
        cast=movie.cast,
        keywords=movie.keywords,
        overview=movie.overview,
        tagline=movie.tagline,
        runtime=movie.runtime,
        vote_average=movie.vote_average,
        popularity=movie.popularity,
        accent_color=movie.accent_color,
        poster_url=poster_url,
        user_rating=user_ratings.get(movie.id),
        in_watchlist=movie.id in watchlist_ids,
    )


@router.get("/genres", response_model=List[str])
def list_genres(rec: HybridRecommender = Depends(get_recommender)):
    return rec.get_all_genres()


@router.get("", response_model=List[MovieOut])
async def list_movies(
    q: Optional[str] = Query(default=None, description="Search title, director, cast, or keyword"),
    genre: Optional[str] = Query(default=None),
    sort: str = Query(default="popularity", pattern="^(popularity|rating|year|title)$"),
    limit: int = Query(default=60, ge=1, le=100),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    user_ratings, watchlist_ids = _user_context(db, user)
    movies = rec.movies

    if genre and genre.lower() != "all":
        movies = [m for m in movies if genre in m.genres]

    if q:
        needle = q.strip().lower()
        movies = [
            m
            for m in movies
            if needle in m.title.lower()
            or needle in m.director.lower()
            or any(needle in c.lower() for c in m.cast)
            or any(needle in k.lower() for k in m.keywords)
            or any(needle in g.lower() for g in m.genres)
        ]

    if sort == "popularity":
        movies = sorted(movies, key=lambda m: m.popularity, reverse=True)
    elif sort == "rating":
        movies = sorted(movies, key=lambda m: m.vote_average, reverse=True)
    elif sort == "year":
        movies = sorted(movies, key=lambda m: m.year, reverse=True)
    elif sort == "title":
        movies = sorted(movies, key=lambda m: m.title.lower())

    return [await to_movie_out(m, user_ratings, watchlist_ids) for m in movies[:limit]]


@router.get("/{movie_id}", response_model=MovieOut)
async def get_movie_detail(
    movie_id: int,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    movie = rec.get_movie(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    user_ratings, watchlist_ids = _user_context(db, user)
    return await to_movie_out(movie, user_ratings, watchlist_ids)


@router.get("/{movie_id}/similar", response_model=List[RecommendationOut])
async def get_similar_movies(
    movie_id: int,
    limit: int = Query(default=8, ge=1, le=20),
    alpha: float = Query(default=0.35, ge=0.0, le=1.0),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    if not rec.get_movie(movie_id):
        raise HTTPException(status_code=404, detail="Movie not found")
    user_ratings, watchlist_ids = _user_context(db, user)
    results = rec.get_similar_movies(movie_id=movie_id, limit=limit, alpha=alpha)
    return [
        RecommendationOut(
            movie=await to_movie_out(r.movie, user_ratings, watchlist_ids),
            score=r.score,
            match_percent=r.match_percent,
            content_score=r.content_score,
            collab_score=r.collab_score,
            reason=r.reason,
            anchor_title=r.anchor_title,
        )
        for r in results
    ]
