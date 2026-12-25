"""Hybrid recommendation endpoints."""

from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.ml.recommender import HybridRecommender, get_recommender
from app.routers.movies import _user_context, to_movie_out
from app.schemas.movie import RecommendationListOut, RecommendationOut
from app.services.auth_service import get_optional_user
from app.db.models import User

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("", response_model=RecommendationListOut)
async def get_recommendations(
    alpha: Optional[float] = Query(
        default=None,
        ge=0.0,
        le=1.0,
        description="0.0 = pure content, 1.0 = pure collaborative, None = dynamic",
    ),
    genre: Optional[str] = Query(default=None),
    limit: int = Query(default=12, ge=1, le=30),
    seed_ids: Optional[str] = Query(
        default=None,
        description="Comma-separated movie IDs for stateless/onboarding preview",
    ),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
    rec: HybridRecommender = Depends(get_recommender),
):
    user_ratings, watchlist_ids = _user_context(db, user)

    effective_ratings: Dict[int, float] = dict(user_ratings)
    if seed_ids:
        for raw_id in seed_ids.split(","):
            raw_id = raw_id.strip()
            if raw_id.isdigit():
                mid = int(raw_id)
                effective_ratings.setdefault(mid, 5.0)

    if alpha is None:
        alpha_used = min(0.60, 0.20 + 0.05 * len(effective_ratings)) if effective_ratings else 0.0
        mode = "auto-hybrid"
    else:
        alpha_used = alpha
        if alpha <= 0.15:
            mode = "content-focused"
        elif alpha >= 0.85:
            mode = "collaborative-focused"
        else:
            mode = "balanced-hybrid"

    results = rec.recommend(
        user_ratings=effective_ratings,
        limit=limit,
        alpha=alpha,
        genre=genre,
    )

    items: List[RecommendationOut] = [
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

    return RecommendationListOut(
        items=items,
        alpha_used=round(alpha_used, 2),
        mode=mode,
        rated_count=len(user_ratings),
    )
