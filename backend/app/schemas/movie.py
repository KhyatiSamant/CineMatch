"""Movie, recommendation, rating, and taste profile schemas."""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class MovieOut(BaseModel):
    id: int
    title: str
    year: int
    genres: List[str]
    director: str
    cast: List[str]
    keywords: List[str]
    overview: str
    tagline: str
    runtime: int
    vote_average: float
    popularity: float
    accent_color: str
    poster_url: Optional[str] = None
    user_rating: Optional[float] = None
    in_watchlist: bool = False


class RecommendationOut(BaseModel):
    movie: MovieOut
    score: float
    match_percent: int
    content_score: float
    collab_score: float
    reason: str
    anchor_title: Optional[str] = None


class RecommendationListOut(BaseModel):
    items: List[RecommendationOut]
    alpha_used: float
    mode: str
    rated_count: int


class RatingIn(BaseModel):
    movie_id: int
    rating: float = Field(..., ge=0.5, le=5.0)


class BatchSeedIn(BaseModel):
    movie_ids: List[int] = Field(..., min_length=1, max_length=20)
    rating: float = Field(default=5.0, ge=1.0, le=5.0)


class GenreStat(BaseModel):
    genre: str
    count: int
    avg_rating: float


class TasteProfileOut(BaseModel):
    rated_count: int
    watchlist_count: int
    average_rating: float
    top_genres: List[GenreStat]
    favorite_directors: List[str]
    rated_movies: List[MovieOut]
    watchlist_movies: List[MovieOut]
