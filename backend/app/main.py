"""FastAPI application entrypoint for CineMatch."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.database import Base, engine
from app.ml.recommender import get_recommender
from app.routers import auth, movies, recommendations, user_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Initialize SQLite tables and warm up the precomputed hybrid ML engine
    Base.metadata.create_all(bind=engine)
    get_recommender()
    yield


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    description="Hybrid Content-Based + Collaborative Filtering Movie Recommendation API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(recommendations.router)
app.include_router(user_data.router)


@app.get("/api/health")
def health_check():
    rec = get_recommender()
    return {"status": "ok", "movies_indexed": rec.n_movies}
