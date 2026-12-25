"use client";

import { useEffect, useState } from "react";
import { Bookmark, Clock, Sparkles, Star, X } from "lucide-react";
import { api } from "@/lib/api";
import { Movie, Recommendation } from "@/lib/types";

interface MovieDetailModalProps {
  movie: Movie | null;
  onClose: () => void;
  onSelectMovie: (movie: Movie) => void;
  onToggleWatchlist: (movieId: number) => void;
  onRate: (movieId: number, rating: number) => void;
}

export function MovieDetailModal({
  movie,
  onClose,
  onSelectMovie,
  onToggleWatchlist,
  onRate,
}: MovieDetailModalProps) {
  const [similar, setSimilar] = useState<Recommendation[]>([]);
  const [loadingSimilar, setLoadingSimilar] = useState(false);

  useEffect(() => {
    if (!movie) return;
    let cancelled = false;
    setLoadingSimilar(true);
    api
      .getSimilarMovies(movie.id, 6)
      .then((res) => {
        if (!cancelled) setSimilar(res);
      })
      .catch(() => {
        if (!cancelled) setSimilar([]);
      })
      .finally(() => {
        if (!cancelled) setLoadingSimilar(false);
      });
    return () => {
      cancelled = true;
    };
  }, [movie]);

  if (!movie) return null;

  return (
    <div
      onClick={onClose}
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-md"
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="relative max-h-[92vh] w-full max-w-4xl overflow-y-auto rounded-3xl border border-cinema-border bg-cinema-surface shadow-2xl"
      >
        {/* Banner */}
        <div
          className="relative p-6 sm:p-8"
          style={{
            background: `linear-gradient(135deg, ${movie.accent_color}44 0%, #12121c 75%)`,
          }}
        >
          <button
            onClick={onClose}
            className="absolute right-5 top-5 rounded-full bg-black/40 p-2 text-zinc-300 backdrop-blur hover:bg-black/70 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>

          <div className="flex flex-col gap-6 sm:flex-row">
            {/* Poster box */}
            <div
              className="flex h-60 w-40 shrink-0 flex-col justify-between rounded-2xl border border-white/10 p-4 shadow-xl"
              style={{
                background: `radial-gradient(circle at 30% 20%, ${movie.accent_color}88, #0b0b12 80%)`,
              }}
            >
              {movie.poster_url ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={movie.poster_url}
                  alt={movie.title}
                  className="-m-4 h-60 w-40 rounded-2xl object-cover"
                />
              ) : (
                <>
                  <span className="text-xs font-semibold text-zinc-300">
                    {movie.year}
                  </span>
                  <div>
                    <p className="text-xs text-zinc-300">{movie.director}</p>
                    <p className="mt-1 text-base font-bold text-white">
                      {movie.title}
                    </p>
                  </div>
                </>
              )}
            </div>

            {/* Metadata */}
            <div className="flex-1 space-y-3">
              <div className="flex flex-wrap items-center gap-2 text-xs text-zinc-300">
                <span className="rounded-md bg-white/10 px-2 py-0.5 font-semibold">
                  {movie.year}
                </span>
                <span className="flex items-center gap-1 rounded-md bg-amber-500/20 px-2 py-0.5 font-semibold text-amber-300">
                  <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                  {movie.vote_average.toFixed(1)}
                </span>
                <span className="flex items-center gap-1 text-zinc-400">
                  <Clock className="h-3.5 w-3.5" />
                  {movie.runtime} min
                </span>
              </div>

              <h2 className="text-2xl font-bold text-white sm:text-3xl">
                {movie.title}
              </h2>
              <p className="text-sm italic text-zinc-300">&ldquo;{movie.tagline}&rdquo;</p>
              <p className="text-sm leading-relaxed text-zinc-300">
                {movie.overview}
              </p>

              <div className="flex flex-wrap gap-1.5 pt-1">
                {movie.genres.map((g) => (
                  <span
                    key={g}
                    className="rounded-full border border-white/15 bg-white/5 px-3 py-0.5 text-xs text-zinc-200"
                  >
                    {g}
                  </span>
                ))}
              </div>

              <div className="pt-1 text-xs text-zinc-400">
                <strong className="text-zinc-200">Director:</strong> {movie.director}
                {" • "}
                <strong className="text-zinc-200">Cast:</strong>{" "}
                {movie.cast.join(", ")}
              </div>

              {/* Actions */}
              <div className="flex flex-wrap items-center gap-3 pt-3">
                <button
                  onClick={() => onToggleWatchlist(movie.id)}
                  className={`flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition ${
                    movie.in_watchlist
                      ? "bg-rose-600 text-white"
                      : "border border-cinema-border bg-cinema-card text-zinc-200 hover:border-zinc-500"
                  }`}
                >
                  <Bookmark
                    className={`h-4 w-4 ${movie.in_watchlist ? "fill-white" : ""}`}
                  />
                  {movie.in_watchlist ? "In Watchlist" : "Add to Watchlist"}
                </button>

                <div className="flex items-center gap-1.5 rounded-xl border border-cinema-border bg-cinema-card px-3 py-1.5">
                  <span className="text-xs text-zinc-400">Your Rating:</span>
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      onClick={() => onRate(movie.id, star)}
                      className="p-0.5 transition hover:scale-125"
                    >
                      <Star
                        className={`h-4 w-4 ${
                          (movie.user_rating ?? 0) >= star
                            ? "fill-amber-400 text-amber-400"
                            : "text-zinc-600 hover:text-amber-300"
                        }`}
                      />
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Similar Movies */}
        <div className="border-t border-cinema-border p-6 sm:p-8">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-rose-400" />
            <h3 className="text-base font-bold text-white">
              Similar Movies (Hybrid Content + Collaborative)
            </h3>
          </div>

          {loadingSimilar ? (
            <p className="mt-4 text-sm text-zinc-400">Finding closest matches...</p>
          ) : (
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {similar.map((rec) => (
                <button
                  key={rec.movie.id}
                  onClick={() => onSelectMovie(rec.movie)}
                  className="flex flex-col justify-between rounded-2xl border border-cinema-border bg-cinema-card p-3.5 text-left transition hover:border-zinc-500"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h4 className="text-sm font-semibold text-white">
                        {rec.movie.title}
                      </h4>
                      <p className="text-xs text-zinc-400">
                        {rec.movie.year} • {rec.movie.director}
                      </p>
                    </div>
                    <span className="shrink-0 rounded-full bg-emerald-500/20 px-2 py-0.5 text-[11px] font-bold text-emerald-300">
                      {rec.match_percent}%
                    </span>
                  </div>
                  <p className="mt-2 line-clamp-2 text-xs text-zinc-400">
                    {rec.reason}
                  </p>
                </button>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
