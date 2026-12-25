"use client";

import { Bookmark, Star, Sparkles } from "lucide-react";
import { Movie } from "@/lib/types";

interface MovieCardProps {
  movie: Movie;
  matchPercent?: number;
  reason?: string;
  contentScore?: number;
  collabScore?: number;
  onSelect: (movie: Movie) => void;
  onToggleWatchlist: (movieId: number) => void;
  onRate: (movieId: number, rating: number) => void;
}

export function MovieCard({
  movie,
  matchPercent,
  reason,
  contentScore,
  collabScore,
  onSelect,
  onToggleWatchlist,
  onRate,
}: MovieCardProps) {
  return (
    <div className="group relative flex flex-col overflow-hidden rounded-2xl border border-cinema-border bg-cinema-card transition duration-300 hover:-translate-y-1 hover:border-zinc-600/80 hover:shadow-2xl hover:shadow-black/60">
      {/* Poster / Visual Header */}
      <div
        onClick={() => onSelect(movie)}
        className="relative aspect-[2/3] w-full cursor-pointer overflow-hidden"
        style={{
          background: `radial-gradient(circle at 25% 20%, ${movie.accent_color}55, #0f101a 75%)`,
        }}
      >
        {movie.poster_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={movie.poster_url}
            alt={movie.title}
            className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full w-full flex-col justify-between p-4">
            <div className="flex items-center justify-between">
              <span className="rounded-md bg-black/40 px-2 py-0.5 text-[11px] font-medium text-zinc-300 backdrop-blur-sm">
                {movie.year}
              </span>
              <span className="flex items-center gap-1 rounded-md bg-black/40 px-2 py-0.5 text-[11px] font-semibold text-amber-400 backdrop-blur-sm">
                <Star className="h-3 w-3 fill-amber-400" />
                {movie.vote_average.toFixed(1)}
              </span>
            </div>

            <div className="my-auto">
              <p className="text-[11px] font-semibold uppercase tracking-widest text-zinc-400">
                {movie.director}
              </p>
              <h3 className="mt-1 text-xl font-bold leading-tight text-white">
                {movie.title}
              </h3>
              <p className="mt-2 line-clamp-2 text-xs italic text-zinc-300/80">
                &ldquo;{movie.tagline}&rdquo;
              </p>
            </div>

            <div className="flex flex-wrap gap-1">
              {movie.genres.slice(0, 3).map((g) => (
                <span
                  key={g}
                  className="rounded-full border border-white/10 bg-white/5 px-2 py-0.5 text-[10px] text-zinc-300"
                >
                  {g}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Match Badge */}
        {matchPercent !== undefined && (
          <div className="absolute left-3 top-3 flex items-center gap-1 rounded-full bg-emerald-500/90 px-2.5 py-1 text-xs font-bold text-zinc-950 shadow-lg backdrop-blur-md">
            <Sparkles className="h-3 w-3" />
            {matchPercent}% Match
          </div>
        )}

        {/* Watchlist Button */}
        <button
          onClick={(e) => {
            e.stopPropagation();
            onToggleWatchlist(movie.id);
          }}
          title={movie.in_watchlist ? "Remove from watchlist" : "Add to watchlist"}
          className={`absolute right-3 top-3 flex h-8 w-8 items-center justify-center rounded-full border backdrop-blur-md transition ${
            movie.in_watchlist
              ? "border-rose-400 bg-rose-600 text-white shadow-lg"
              : "border-white/15 bg-black/50 text-zinc-200 hover:bg-black/80"
          }`}
        >
          <Bookmark className={`h-4 w-4 ${movie.in_watchlist ? "fill-white" : ""}`} />
        </button>

        {/* Bottom Gradient Overlay */}
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-cinema-card via-cinema-card/40 to-transparent" />
      </div>

      {/* Card Body */}
      <div className="flex flex-1 flex-col justify-between p-3.5">
        <div>
          <div className="flex items-start justify-between gap-2">
            <h4
              onClick={() => onSelect(movie)}
              className="cursor-pointer line-clamp-1 text-sm font-semibold text-white hover:text-rose-400"
            >
              {movie.title}
            </h4>
            <span className="shrink-0 text-xs text-zinc-400">{movie.year}</span>
          </div>

          {reason ? (
            <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-zinc-400">
              {reason}
            </p>
          ) : (
            <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-zinc-400">
              {movie.overview}
            </p>
          )}
        </div>

        {/* Score Breakdown + Quick Star Rating */}
        <div className="mt-3 space-y-2 border-t border-cinema-border/70 pt-2.5">
          {contentScore !== undefined && collabScore !== undefined && (
            <div className="flex items-center gap-2 text-[10px] text-zinc-400">
              <span className="shrink-0">Content {Math.round(contentScore * 100)}%</span>
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-zinc-800">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-sky-400 to-rose-500"
                  style={{
                    width: `${Math.max(15, Math.round(((contentScore + collabScore) / 2) * 100))}%`,
                  }}
                />
              </div>
              <span className="shrink-0">Collab {Math.round(collabScore * 100)}%</span>
            </div>
          )}

          <div className="flex items-center justify-between">
            <span className="text-[11px] text-zinc-500">
              {movie.user_rating ? `Your rating: ${movie.user_rating}★` : "Rate:"}
            </span>
            <div className="flex items-center gap-0.5">
              {[1, 2, 3, 4, 5].map((star) => {
                const active = (movie.user_rating ?? 0) >= star;
                return (
                  <button
                    key={star}
                    onClick={() => onRate(movie.id, star)}
                    title={`Rate ${star} star${star > 1 ? "s" : ""}`}
                    className="p-0.5 transition hover:scale-125"
                  >
                    <Star
                      className={`h-3.5 w-3.5 ${
                        active
                          ? "fill-amber-400 text-amber-400"
                          : "text-zinc-600 hover:text-amber-300"
                      }`}
                    />
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
