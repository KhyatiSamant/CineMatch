"""Unit and API integration tests for CineMatch hybrid recommender and FastAPI routes."""

from fastapi.testclient import TestClient
from app.main import app
from app.ml.recommender import HybridRecommender


def test_content_and_collaborative_similarity():
    rec = HybridRecommender()
    assert rec.n_movies >= 60

    # Inception (id=1) should match Interstellar (id=2), Memento (id=17), The Prestige (id=18), etc.
    similar = rec.get_similar_movies(movie_id=1, limit=6, alpha=0.35)
    assert len(similar) == 6
    similar_ids = {r.movie.id for r in similar}
    assert any(mid in similar_ids for mid in (2, 4, 8, 17, 18))
    for item in similar:
        assert 60 <= item.match_percent <= 99
        assert item.reason


def test_hybrid_blending_and_cold_start():
    rec = HybridRecommender()

    # Cold start
    cold = rec.recommend(user_ratings={}, limit=5)
    assert len(cold) == 5

    # Sci-fi / Nolan fan
    content_only = rec.recommend(user_ratings={1: 5.0, 2: 5.0}, limit=8, alpha=0.0)
    collab_only = rec.recommend(user_ratings={1: 5.0, 2: 5.0}, limit=8, alpha=1.0)
    assert len(content_only) == 8
    assert len(collab_only) == 8
    # Rated movies must be excluded
    assert all(r.movie.id not in (1, 2) for r in content_only)
    assert all(r.movie.id not in (1, 2) for r in collab_only)


def test_api_end_to_end_guest_seed_rate_and_recommend():
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["movies_indexed"] >= 60

        guest_resp = client.post("/api/auth/guest")
        assert guest_resp.status_code == 201
        token = guest_resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Seed onboarding movies (Spirited Away + Princess Mononoke)
        seed_resp = client.post("/api/user/seed", json={"movie_ids": [19, 20], "rating": 5.0}, headers=headers)
        assert seed_resp.status_code == 200
        assert seed_resp.json()["seeded_count"] == 2

        # Fetch personalized recommendations
        rec_resp = client.get("/api/recommendations?limit=8", headers=headers)
        assert rec_resp.status_code == 200
        data = rec_resp.json()
        assert data["rated_count"] == 2
        assert len(data["items"]) == 8

        # Toggle watchlist & check profile
        top_id = data["items"][0]["movie"]["id"]
        wl_resp = client.post(f"/api/user/watchlist/{top_id}", headers=headers)
        assert wl_resp.status_code == 200
        assert wl_resp.json()["in_watchlist"] is True

        profile_resp = client.get("/api/user/profile", headers=headers)
        assert profile_resp.status_code == 200
        profile = profile_resp.json()
        assert profile["rated_count"] == 2
        assert profile["watchlist_count"] == 1
        assert len(profile["top_genres"]) > 0
