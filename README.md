# CineMatch

A hybrid movie recommendation platform powered by **Content-Based Filtering** (weighted TF-IDF + cosine similarity) and **Collaborative Filtering** (TruncatedSVD matrix factorization + item-item similarity), with explainable match scores, dynamic blending, and a dark-mode cinematic UI.

## Features
- **Hybrid Recommendation Engine:** Dynamically blends Content-Based and Collaborative Filtering scores with a user-tunable **Content ↔ Collaborative** slider and diversity re-ranking.
- **Explainable Matches:** Every recommendation explains *why* it was chosen (shared genres, directors, themes, and collaborative viewer overlap) along with a Content vs. Collaborative score breakdown.
- **Cold-Start Onboarding:** Pick 3–5 favorite movies on first launch to immediately generate personalized recommendations.
- **Live Feedback Loop:** Rate movies (1–5 stars) or save them to your watchlist to refine your taste profile in real time.
- **Fast Precomputed Lookups:** Similarity matrices and SVD embeddings are precomputed at startup for sub-50ms recommendations.
- **Optional TMDB Enrichment:** Works out-of-the-box with a bundled curated dataset; optionally add `TMDB_API_KEY` for live TMDB posters and trailers.

## Tech Stack
- **Backend:** Python 3.11+, FastAPI, SQLAlchemy (SQLite), scikit-learn, SciPy, NumPy, PyJWT
- **Frontend:** Next.js (App Router), React, TypeScript, Tailwind CSS

## Quick Start

### 1. Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
API docs available at `http://localhost:8000/docs`.

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000`.
