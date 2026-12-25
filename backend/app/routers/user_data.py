"""User ratings, watchlist, onboarding seed, and taste profile routes."""

from collections import Counter, defaultdict
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Rating, User, WatchlistItem
from app.ml.recommender import HybridRecommender, get_recommender
from app.routers.movies import _user_context, to_movie_out
from app.schemas.movie import BatchSeedIn, GenreStat, MovieOut, RatingIn, TasteProfileOut
from app.services.auth_service import get_current_user

router = APIRouter(prefix="/api/user", tags=["user"])


@router.post("/ratings", status_code=status.HTTP_200_OK)
def upsert_rating(
    payload: RatingIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    if not rec.get_movie(payload.movie_id):
        raise HTTPException(status_code=404, detail="Movie not found")

    existing = (
        db.query(Rating)
        .filter(Rating.user_id == user.id, Rating.movie_id == payload.movie_id)
        .first()
    )
    if existing:
        existing.rating = payload.rating
    else:
        db.add(Rating(user_id=user.id, movie_id=payload.movie_id, rating=payload.rating))
    db.commit()
    return {"status": "ok", "movie_id": payload.movie_id, "rating": payload.rating}


@router.delete("/ratings/{movie_id}", status_code=status.HTTP_200_OK)
def delete_rating(
    movie_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    db.query(Rating).filter(Rating.user_id == user.id, Rating.movie_id == movie_id).delete()
    db.commit()
    return {"status": "deleted", "movie_id": movie_id}


@router.post("/seed", status_code=status.HTTP_200_OK)
def seed_onboarding_ratings(
    payload: BatchSeedIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    saved = 0
    for mid in payload.movie_ids:
        if not rec.get_movie(mid):
            continue
        existing = (
            db.query(Rating).filter(Rating.user_id == user.id, Rating.movie_id == mid).first()
        )
        if existing:
            existing.rating = payload.rating
        else:
            db.add(Rating(user_id=user.id, movie_id=mid, rating=payload.rating))
        saved += 1
    db.commit()
    return {"status": "ok", "seeded_count": saved}


@router.post("/watchlist/{movie_id}", status_code=status.HTTP_200_OK)
def toggle_watchlist(
    movie_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    if not rec.get_movie(movie_id):
        raise HTTPException(status_code=404, detail="Movie not found")

    existing = (
        db.query(WatchlistItem)
        .filter(WatchlistItem.user_id == user.id, WatchlistItem.movie_id == movie_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"in_watchlist": False, "movie_id": movie_id}

    db.add(WatchlistItem(user_id=user.id, movie_id=movie_id))
    db.commit()
    return {"in_watchlist": True, "movie_id": movie_id}


@router.get("/profile", response_model=TasteProfileOut)
async def get_taste_profile(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    user_ratings, watchlist_ids = _user_context(db, user)

    genre_ratings: dict[str, list[float]] = defaultdict(list)
    director_scores: Counter[str] = Counter()
    rated_movies: List[MovieOut] = []

    for mid, rating in sorted(user_ratings.items(), key=lambda x: x[1], reverse=True):
        movie = rec.get_movie(mid)
        if not movie:
            continue
        rated_movies.append(await to_movie_out(movie, user_ratings, watchlist_ids))
        for g in movie.genres:
            genre_ratings[g].append(rating)
        if rating >= 4.0:
            director_scores[movie.director] += 1

    watchlist_movies: List[MovieOut] = []
    for mid in watchlist_ids:
        movie = rec.get_movie(mid)
        if movie:
            watchlist_movies.append(await to_movie_out(movie, user_ratings, watchlist_ids))

    top_genres = [
        GenreStat(
            genre=g,
            count=len(vals),
            avg_rating=round(sum(vals) / len(vals), 2),
        )
        for g, vals in genre_ratings.items()
    ]
    top_genres.sort(key=lambda s: (s.count, s.avg_rating), reverse=True)

    avg_rating = (
        round(sum(user_ratings.values()) / len(user_ratings), 2) if user_ratings else 0.0
    )

    return TasteProfileOut(
        rated_count=len(rated_movies),
        watchlist_count=len(watchlist_movies),
        average_rating=avg_rating,
        top_genres=top_genres[:6],
        favorite_directors=[d for d, _ in director_scores.most_common(4)],
        rated_movies=rated_movies,
        watchlist_movies=watchlist_movies,
    )
