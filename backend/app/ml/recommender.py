"""Hybrid Movie Recommendation Engine (Content-Based + Collaborative Filtering)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Sequence
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.ml.dataset import MOVIES, MovieRecord, build_collaborative_matrix


@dataclass
class RecommendationResult:
    movie: MovieRecord
    score: float
    match_percent: int
    content_score: float
    collab_score: float
    reason: str
    anchor_title: Optional[str]


def _normalize_scores(arr: np.ndarray) -> np.ndarray:
    """Min-max normalize a 1D array to [0, 1] safely."""
    if arr.size == 0:
        return arr
    min_v = float(np.min(arr))
    max_v = float(np.max(arr))
    if max_v - min_v < 1e-8:
        return np.zeros_like(arr, dtype=np.float32)
    return ((arr - min_v) / (max_v - min_v)).astype(np.float32)


class HybridRecommender:
    """Precomputed in-memory hybrid recommender for sub-50ms inference."""

    def __init__(self, movies: Sequence[MovieRecord] = MOVIES) -> None:
        self.movies: List[MovieRecord] = list(movies)
        self.n_movies: int = len(self.movies)
        self.id_to_idx: Dict[int, int] = {m.id: i for i, m in enumerate(self.movies)}
        self.movies_by_id: Dict[int, MovieRecord] = {m.id: m for m in self.movies}

        # 1. Precompute Content-Based TF-IDF Similarity Matrix
        corpus = [self._build_feature_document(m) for m in self.movies]
        self._vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000,
        )
        tfidf_matrix = self._vectorizer.fit_transform(corpus)
        self.content_sim: np.ndarray = cosine_similarity(tfidf_matrix).astype(np.float32)
        np.fill_diagonal(self.content_sim, 0.0)

        # 2. Precompute Collaborative Filtering Similarity Matrix (TruncatedSVD + Item-Item)
        rating_matrix, _, _ = build_collaborative_matrix()
        centered = self._mean_center_users(rating_matrix)

        n_components = min(12, self.n_movies - 1, rating_matrix.shape[0] - 1)
        svd = TruncatedSVD(n_components=n_components, random_state=42)
        # Transpose so items are rows: shape (n_movies, n_users)
        item_latent = svd.fit_transform(centered.T)
        latent_sim = cosine_similarity(item_latent).astype(np.float32)
        item_item_sim = cosine_similarity(centered.T).astype(np.float32)

        self.collab_sim: np.ndarray = (0.65 * latent_sim + 0.35 * item_item_sim).astype(np.float32)
        np.fill_diagonal(self.collab_sim, 0.0)

        # 3. Quality + Popularity prior in [0, 1]
        raw_quality = np.array(
            [0.7 * (m.vote_average / 10.0) + 0.3 * (m.popularity / 100.0) for m in self.movies],
            dtype=np.float32,
        )
        self.quality_prior: np.ndarray = _normalize_scores(raw_quality)

    @staticmethod
    def _build_feature_document(movie: MovieRecord) -> str:
        """Build weighted text representation for TF-IDF content similarity."""
        genres = " ".join([g.lower().replace(" ", "_") for g in movie.genres] * 3)
        director_token = movie.director.lower().replace(" ", "_")
        director = " ".join([director_token] * 3)
        cast = " ".join([c.lower().replace(" ", "_") for c in movie.cast[:4]] * 2)
        keywords = " ".join([k.lower().replace(" ", "_") for k in movie.keywords] * 2)
        decade = f"decade_{(movie.year // 10) * 10}s"
        return f"{genres} {director} {cast} {keywords} {decade} {movie.overview.lower()}"

    @staticmethod
    def _mean_center_users(matrix: np.ndarray) -> np.ndarray:
        """Mean-center each user's non-zero ratings to remove rating scale bias."""
        centered = matrix.copy()
        for u in range(centered.shape[0]):
            rated_mask = centered[u] > 0
            if np.any(rated_mask):
                user_mean = float(np.mean(centered[u, rated_mask]))
                centered[u, rated_mask] -= user_mean
        return centered

    def get_all_genres(self) -> List[str]:
        genres = sorted({g for m in self.movies for g in m.genres})
        return genres

    def get_movie(self, movie_id: int) -> Optional[MovieRecord]:
        return self.movies_by_id.get(movie_id)

    def get_similar_movies(
        self,
        movie_id: int,
        limit: int = 8,
        alpha: float = 0.35,
    ) -> List[RecommendationResult]:
        """Find movies similar to a single target movie using hybrid similarity."""
        if movie_id not in self.id_to_idx:
            return []
        idx = self.id_to_idx[movie_id]
        target = self.movies[idx]

        c_scores = _normalize_scores(self.content_sim[idx])
        cf_scores = _normalize_scores(self.collab_sim[idx])
        blended = (1.0 - alpha) * c_scores + alpha * cf_scores + 0.05 * self.quality_prior

        ranked_indices = np.argsort(-blended)
        results: List[RecommendationResult] = []
        for cand_idx in ranked_indices:
            if cand_idx == idx:
                continue
            cand = self.movies[int(cand_idx)]
            c_val = float(c_scores[cand_idx])
            cf_val = float(cf_scores[cand_idx])
            score = float(blended[cand_idx])
            match_pct = int(min(99, max(62, round(58 + score * 40))))
            reason = self._build_pair_reason(target, cand, c_val, cf_val)
            results.append(
                RecommendationResult(
                    movie=cand,
                    score=round(score, 4),
                    match_percent=match_pct,
                    content_score=round(c_val, 4),
                    collab_score=round(cf_val, 4),
                    reason=reason,
                    anchor_title=target.title,
                )
            )
            if len(results) >= limit:
                break
        return results

    def recommend(
        self,
        user_ratings: Dict[int, float],
        limit: int = 12,
        alpha: Optional[float] = None,
        genre: Optional[str] = None,
        exclude_ids: Optional[Sequence[int]] = None,
    ) -> List[RecommendationResult]:
        """
        Generate personalized hybrid recommendations for a user.

        Args:
            user_ratings: Mapping of movie_id -> rating (1.0 to 5.0).
            limit: Number of recommendations to return.
            alpha: Collaborative weight in [0.0, 1.0]. If None, scales dynamically
                   with the number of ratings (cold-start aware).
            genre: Optional genre filter.
            exclude_ids: Movie IDs to exclude (e.g., already rated or watchlisted).
        """
        excluded = set(user_ratings.keys())
        if exclude_ids:
            excluded.update(exclude_ids)

        valid_ratings = {
            mid: rating for mid, rating in user_ratings.items() if mid in self.id_to_idx
        }

        # Cold-start fallback when no ratings exist
        if not valid_ratings:
            return self._cold_start_recommendations(limit=limit, genre=genre, excluded=excluded)

        # Dynamic alpha: lean on content when user has few ratings, shift toward CF with more data
        if alpha is None:
            effective_alpha = min(0.60, 0.20 + 0.05 * len(valid_ratings))
        else:
            effective_alpha = float(np.clip(alpha, 0.0, 1.0))

        # Convert 1..5 ratings to preference weights in [-1.0, +1.0]
        # Give a small positive baseline (+0.15) for 3.5+ so liked movies dominate
        weights: Dict[int, float] = {}
        for mid, r in valid_ratings.items():
            w = (r - 2.75) / 2.25
            weights[self.id_to_idx[mid]] = float(np.clip(w, -1.0, 1.0))

        # If all ratings are neutral/negative, fall back to treating highest-rated as positive seeds
        if all(w <= 0 for w in weights.values()):
            best_idx = max(weights, key=lambda i: weights[i])
            weights[best_idx] = 0.5

        content_raw = np.zeros(self.n_movies, dtype=np.float32)
        collab_raw = np.zeros(self.n_movies, dtype=np.float32)
        weight_norm = sum(abs(w) for w in weights.values()) or 1.0

        for idx, w in weights.items():
            content_raw += w * self.content_sim[:, idx]
            collab_raw += w * self.collab_sim[:, idx]

        content_raw /= weight_norm
        collab_raw /= weight_norm

        content_scores = _normalize_scores(content_raw)
        collab_scores = _normalize_scores(collab_raw)

        blended = (
            (1.0 - effective_alpha) * content_scores
            + effective_alpha * collab_scores
            + 0.08 * self.quality_prior
        )

        # Filter candidates
        candidate_indices: List[int] = []
        for idx, movie in enumerate(self.movies):
            if movie.id in excluded:
                continue
            if genre and genre.lower() != "all" and genre not in movie.genres:
                continue
            candidate_indices.append(idx)

        # Diversity-aware greedy selection (penalize repeated directors & heavy genre clones)
        selected_indices: List[int] = []
        director_counts: Dict[str, int] = {}
        remaining = set(candidate_indices)

        while remaining and len(selected_indices) < limit:
            best_idx = None
            best_adj_score = -1e9
            for idx in remaining:
                movie = self.movies[idx]
                dir_penalty = 0.08 * director_counts.get(movie.director, 0)
                adj_score = float(blended[idx]) - dir_penalty
                if adj_score > best_adj_score:
                    best_adj_score = adj_score
                    best_idx = idx

            if best_idx is None:
                break
            selected_indices.append(best_idx)
            remaining.remove(best_idx)
            chosen_dir = self.movies[best_idx].director
            director_counts[chosen_dir] = director_counts.get(chosen_dir, 0) + 1

        # Build explainable results
        positive_rated_indices = [idx for idx, w in weights.items() if w > 0]
        results: List[RecommendationResult] = []
        for idx in selected_indices:
            cand = self.movies[idx]
            c_val = float(content_scores[idx])
            cf_val = float(collab_scores[idx])
            raw_score = float(blended[idx])
            match_pct = int(min(99, max(64, round(60 + raw_score * 38))))

            anchor = self._find_best_anchor(idx, positive_rated_indices, weights, effective_alpha)
            if anchor is not None:
                reason = self._build_pair_reason(anchor, cand, c_val, cf_val)
                anchor_title = anchor.title
            else:
                reason = f"Top-rated {cand.genres[0]} pick matching your taste profile"
                anchor_title = None

            results.append(
                RecommendationResult(
                    movie=cand,
                    score=round(raw_score, 4),
                    match_percent=match_pct,
                    content_score=round(c_val, 4),
                    collab_score=round(cf_val, 4),
                    reason=reason,
                    anchor_title=anchor_title,
                )
            )

        return results

    def _cold_start_recommendations(
        self,
        limit: int,
        genre: Optional[str],
        excluded: set[int],
    ) -> List[RecommendationResult]:
        candidates = [
            (i, m)
            for i, m in enumerate(self.movies)
            if m.id not in excluded and (not genre or genre.lower() == "all" or genre in m.genres)
        ]
        candidates.sort(key=lambda pair: float(self.quality_prior[pair[0]]), reverse=True)
        results: List[RecommendationResult] = []
        for idx, movie in candidates[:limit]:
            prior = float(self.quality_prior[idx])
            results.append(
                RecommendationResult(
                    movie=movie,
                    score=round(prior, 4),
                    match_percent=int(round(75 + prior * 20)),
                    content_score=0.0,
                    collab_score=round(prior, 4),
                    reason=f"Acclaimed {movie.genres[0]} favorite — rate 3+ movies to personalize",
                    anchor_title=None,
                )
            )
        return results

    def _find_best_anchor(
        self,
        cand_idx: int,
        positive_indices: List[int],
        weights: Dict[int, float],
        alpha: float,
    ) -> Optional[MovieRecord]:
        if not positive_indices:
            return None
        best_idx = max(
            positive_indices,
            key=lambda r_idx: weights[r_idx]
            * ((1.0 - alpha) * self.content_sim[cand_idx, r_idx] + alpha * self.collab_sim[cand_idx, r_idx]),
        )
        return self.movies[best_idx]

    @staticmethod
    def _build_pair_reason(
        anchor: MovieRecord,
        cand: MovieRecord,
        content_score: float,
        collab_score: float,
    ) -> str:
        shared_genres = [g for g in cand.genres if g in anchor.genres]
        shared_keywords = [k for k in cand.keywords if k in anchor.keywords]
        parts: List[str] = []

        if cand.director == anchor.director:
            parts.append(f"Same director ({cand.director}) as {anchor.title}")
        elif shared_genres:
            genre_str = " & ".join(shared_genres[:2])
            parts.append(f"Shares {genre_str} DNA with {anchor.title}")
        else:
            parts.append(f"Paired with {anchor.title} by similar viewers")

        if shared_keywords:
            parts.append(f"themes: {', '.join(shared_keywords[:2])}")
        elif collab_score >= content_score and collab_score > 0.45:
            parts.append("high collaborative viewer overlap")

        return " • ".join(parts)


@lru_cache(maxsize=1)
def get_recommender() -> HybridRecommender:
    return HybridRecommender()
