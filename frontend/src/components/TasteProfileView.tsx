"use client";

import { Bookmark, Film, Star, Sparkles } from "lucide-react";
import { Movie, TasteProfile } from "@/lib/types";
import { MovieCard } from "./MovieCard";

interface TasteProfileViewProps {
  profile: TasteProfile | null;
  onSelectMovie: (movie: Movie) => void;
  onToggleWatchlist: (movieId: number) => void;
  onRate: (movieId: number, rating: number) => void;
  onOpenOnboarding: () => void;
}

export function TasteProfileView({
  profile,
  onSelectMovie,
  onToggleWatchlist,
  onRate,
  onOpenOnboarding,
}: TasteProfileViewProps) {
  if (!profile) {
    return (
      <div className="rounded-2xl border border-cinema-border bg-cinema-surface p-10 text-center text-zinc-400">
        Loading your taste profile...
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-cinema-border bg-cinema-surface p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-zinc-400">
            <Star className="h-4 w-4 text-amber-400" />
            Movies Rated
          </div>
          <p className="mt-2 text-3xl font-bold text-white">{profile.rated_count}</p>
          <p className="mt-1 text-xs text-zinc-400">
            Average rating: {profile.average_rating || "—"} ★
          </p>
        </div>

        <div className="rounded-2xl border border-cinema-border bg-cinema-surface p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-zinc-400">
            <Bookmark className="h-4 w-4 text-rose-400" />
            Watchlist
          </div>
          <p className="mt-2 text-3xl font-bold text-white">
            {profile.watchlist_count}
          </p>
          <p className="mt-1 text-xs text-zinc-400">Saved for later</p>
        </div>

        <div className="rounded-2xl border border-cinema-border bg-cinema-surface p-5">
          <div className="flex items-center gap-2 text-xs font-medium text-zinc-400">
            <Film className="h-4 w-4 text-sky-400" />
            Favorite Directors
          </div>
          <p className="mt-2 text-sm font-semibold text-white">
            {profile.favorite_directors.length > 0
              ? profile.favorite_directors.join(", ")
              : "Rate 4+ star movies to unlock"}
          </p>
        </div>
      </div>

      {/* Top Genres */}
      {profile.top_genres.length > 0 && (
        <div className="rounded-2xl border border-cinema-border bg-cinema-surface p-5">
          <h3 className="text-sm font-semibold text-white">Your Genre Affinity</h3>
          <div className="mt-4 space-y-3">
            {profile.top_genres.map((g) => (
              <div key={g.genre} className="flex items-center gap-3">
                <span className="w-24 text-xs font-medium text-zinc-300">
                  {g.genre}
                </span>
                <div className="h-2.5 flex-1 overflow-hidden rounded-full bg-zinc-800">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-rose-500 to-amber-400"
                    style={{
                      width: `${Math.min(100, Math.round((g.avg_rating / 5) * 100))}%`,
                    }}
                  />
                </div>
                <span className="w-24 text-right text-xs text-zinc-400">
                  {g.avg_rating}★ ({g.count})
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Watchlist */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-bold text-white">Your Watchlist</h3>
        </div>
        {profile.watchlist_movies.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-cinema-border p-8 text-center text-sm text-zinc-400">
            Your watchlist is empty. Click the bookmark icon on any movie to save it.
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {profile.watchlist_movies.map((m) => (
              <MovieCard
                key={m.id}
                movie={m}
                onSelect={onSelectMovie}
                onToggleWatchlist={onToggleWatchlist}
                onRate={onRate}
              />
            ))}
          </div>
        )}
      </section>

      {/* Rated Movies */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-lg font-bold text-white">Rated Movies</h3>
          <button
            onClick={onOpenOnboarding}
            className="inline-flex items-center gap-1.5 rounded-xl bg-rose-600/15 px-3 py-1.5 text-xs font-semibold text-rose-400 hover:bg-rose-600/25"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Add More Favorites
          </button>
        </div>
        {profile.rated_movies.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-cinema-border p-8 text-center text-sm text-zinc-400">
            No ratings yet. Rate movies or run Taste Calibration to personalize your feed.
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
            {profile.rated_movies.map((m) => (
              <MovieCard
                key={m.id}
                movie={m}
                onSelect={onSelectMovie}
                onToggleWatchlist={onToggleWatchlist}
                onRate={onRate}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
