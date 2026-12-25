"use client";

import { useCallback, useEffect, useState } from "react";
import { Sparkles, RefreshCw } from "lucide-react";
import { api, getStoredToken, setStoredToken } from "@/lib/api";
import { Movie, Recommendation, TasteProfile, User } from "@/lib/types";
import { ActiveTab, Navbar } from "@/components/Navbar";
import { HybridControls } from "@/components/HybridControls";
import { MovieCard } from "@/components/MovieCard";
import { OnboardingModal } from "@/components/OnboardingModal";
import { MovieDetailModal } from "@/components/MovieDetailModal";
import { TasteProfileView } from "@/components/TasteProfileView";
import { AuthModal } from "@/components/AuthModal";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<ActiveTab>("discover");
  const [user, setUser] = useState<User | null>(null);
  const [genres, setGenres] = useState<string[]>([]);
  const [selectedGenre, setSelectedGenre] = useState<string>("All");
  const [alpha, setAlpha] = useState<number | null>(null);
  const [alphaUsed, setAlphaUsed] = useState<number>(0.25);
  const [mode, setMode] = useState<string>("auto-hybrid");
  const [ratedCount, setRatedCount] = useState<number>(0);

  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [allMovies, setAllMovies] = useState<Movie[]>([]);
  const [profile, setProfile] = useState<TasteProfile | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [sortBy, setSortBy] = useState<string>("popularity");

  const [selectedMovie, setSelectedMovie] = useState<Movie | null>(null);
  const [showOnboarding, setShowOnboarding] = useState(false);
  const [showAuth, setShowAuth] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const ensureSession = useCallback(async () => {
    const token = getStoredToken();
    if (token) {
      try {
        const me = await api.me();
        setUser(me);
        return;
      } catch {
        setStoredToken(null);
      }
    }
    const guest = await api.createGuest();
    setStoredToken(guest.access_token);
    setUser(guest.user);
  }, []);

  const loadRecommendations = useCallback(async () => {
    const res = await api.getRecommendations({
      alpha,
      genre: selectedGenre,
      limit: 15,
    });
    setRecommendations(res.items);
    setAlphaUsed(res.alpha_used);
    setMode(res.mode);
    setRatedCount(res.rated_count);
  }, [alpha, selectedGenre]);

  const loadMovies = useCallback(async () => {
    const list = await api.getMovies({
      q: searchQuery || undefined,
      genre: selectedGenre,
      sort: sortBy,
      limit: 60,
    });
    setAllMovies(list);
  }, [searchQuery, selectedGenre, sortBy]);

  const loadProfile = useCallback(async () => {
    try {
      const p = await api.getProfile();
      setProfile(p);
      setRatedCount(p.rated_count);
    } catch {
      setProfile(null);
    }
  }, []);

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        setLoading(true);
        await ensureSession();
        const [genreList] = await Promise.all([api.getGenres()]);
        if (mounted) setGenres(genreList);
        await Promise.all([loadRecommendations(), loadMovies(), loadProfile()]);
      } catch (err) {
        if (mounted) {
          setError(
            err instanceof Error
              ? err.message
              : "Could not connect to CineMatch API"
          );
        }
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, [ensureSession, loadRecommendations, loadMovies, loadProfile]);

  useEffect(() => {
    if (!loading) {
      loadRecommendations().catch(() => {});
    }
  }, [alpha, selectedGenre, loading, loadRecommendations]);

  useEffect(() => {
    if (!loading) {
      loadMovies().catch(() => {});
    }
  }, [searchQuery, selectedGenre, sortBy, loading, loadMovies]);

  const refreshAll = async () => {
    await Promise.all([loadRecommendations(), loadMovies(), loadProfile()]);
  };

  const handleRate = async (movieId: number, rating: number) => {
    await api.rateMovie(movieId, rating);
    if (selectedMovie?.id === movieId) {
      setSelectedMovie((prev) => (prev ? { ...prev, user_rating: rating } : null));
    }
    await refreshAll();
  };

  const handleToggleWatchlist = async (movieId: number) => {
    const res = await api.toggleWatchlist(movieId);
    if (selectedMovie?.id === movieId) {
      setSelectedMovie((prev) =>
        prev ? { ...prev, in_watchlist: res.in_watchlist } : null
      );
    }
    await refreshAll();
  };

  const handleOnboardingComplete = async (selectedIds: number[]) => {
    await api.seedMovies(selectedIds);
    await refreshAll();
    setActiveTab("discover");
  };

  const handleLogout = async () => {
    setStoredToken(null);
    const guest = await api.createGuest();
    setStoredToken(guest.access_token);
    setUser(guest.user);
    await refreshAll();
  };

  return (
    <div className="min-h-screen bg-cinema-bg">
      <Navbar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        user={user}
        ratedCount={ratedCount}
        onOpenOnboarding={() => setShowOnboarding(true)}
        onOpenAuth={() => setShowAuth(true)}
        onLogout={handleLogout}
      />

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
        {error && (
          <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">
            {error} — make sure the FastAPI backend is running on port 8000.
          </div>
        )}

        {/* Hero / Cold-Start Callout */}
        {activeTab === "discover" && ratedCount < 3 && (
          <div className="relative overflow-hidden rounded-3xl border border-rose-500/30 bg-gradient-to-r from-rose-950/60 via-cinema-surface to-amber-950/40 p-6 sm:p-8">
            <div className="flex flex-col items-start justify-between gap-4 sm:flex-row sm:items-center">
              <div className="max-w-2xl">
                <div className="inline-flex items-center gap-1.5 rounded-full bg-rose-500/20 px-3 py-1 text-xs font-semibold text-rose-300">
                  <Sparkles className="h-3.5 w-3.5" />
                  Personalize Your Feed
                </div>
                <h1 className="mt-2 text-2xl font-bold text-white sm:text-3xl">
                  Tell us 3 movies you love
                </h1>
                <p className="mt-1 text-sm text-zinc-300">
                  Right now you&apos;re seeing acclaimed picks. Calibrate your taste
                  in 10 seconds to unlock hybrid Content + Collaborative matches.
                </p>
              </div>
              <button
                onClick={() => setShowOnboarding(true)}
                className="shrink-0 rounded-xl bg-rose-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-rose-600/30 transition hover:bg-rose-500"
              >
                Calibrate Taste
              </button>
            </div>
          </div>
        )}

        {/* Hybrid Controls */}
        {activeTab === "discover" && (
          <HybridControls
            alpha={alpha}
            onAlphaChange={setAlpha}
            alphaUsed={alphaUsed}
            mode={mode}
            genres={genres}
            selectedGenre={selectedGenre}
            onGenreChange={setSelectedGenre}
          />
        )}

        {/* Discover Tab */}
        {activeTab === "discover" && (
          <section className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-white">
                  {ratedCount > 0 ? "Recommended For You" : "Acclaimed Picks"}
                </h2>
                <p className="text-xs text-zinc-400">
                  {ratedCount > 0
                    ? `Personalized from ${ratedCount} rated movie${ratedCount > 1 ? "s" : ""} • Content ${Math.round((1 - alphaUsed) * 100)}% / Collaborative ${Math.round(alphaUsed * 100)}%`
                    : "Rate movies or calibrate your taste to unlock personalized hybrid scores"}
                </p>
              </div>
              <button
                onClick={() => loadRecommendations()}
                className="inline-flex items-center gap-1.5 rounded-xl border border-cinema-border bg-cinema-surface px-3 py-1.5 text-xs font-medium text-zinc-300 hover:border-zinc-500 hover:text-white"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                Refresh
              </button>
            </div>

            {loading ? (
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
                {Array.from({ length: 10 }).map((_, idx) => (
                  <div
                    key={idx}
                    className="aspect-[2/3] animate-pulse rounded-2xl bg-cinema-surface"
                  />
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
                {recommendations.map((rec) => (
                  <MovieCard
                    key={rec.movie.id}
                    movie={rec.movie}
                    matchPercent={rec.match_percent}
                    reason={rec.reason}
                    contentScore={rec.content_score}
                    collabScore={rec.collab_score}
                    onSelect={setSelectedMovie}
                    onToggleWatchlist={handleToggleWatchlist}
                    onRate={handleRate}
                  />
                ))}
              </div>
            )}
          </section>
        )}

        {/* Browse All Tab */}
        {activeTab === "browse" && (
          <section className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-xl font-bold text-white">
                Explore Catalog ({allMovies.length})
              </h2>
              <div className="flex items-center gap-2">
                <select
                  value={selectedGenre}
                  onChange={(e) => setSelectedGenre(e.target.value)}
                  className="rounded-xl border border-cinema-border bg-cinema-surface px-3 py-1.5 text-xs text-zinc-200 outline-none"
                >
                  {["All", ...genres].map((g) => (
                    <option key={g} value={g}>
                      {g}
                    </option>
                  ))}
                </select>

                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                  className="rounded-xl border border-cinema-border bg-cinema-surface px-3 py-1.5 text-xs text-zinc-200 outline-none"
                >
                  <option value="popularity">Most Popular</option>
                  <option value="rating">Highest Rated</option>
                  <option value="year">Newest First</option>
                  <option value="title">A–Z</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
              {allMovies.map((m) => (
                <MovieCard
                  key={m.id}
                  movie={m}
                  onSelect={setSelectedMovie}
                  onToggleWatchlist={handleToggleWatchlist}
                  onRate={handleRate}
                />
              ))}
            </div>
          </section>
        )}

        {/* Taste Profile Tab */}
        {activeTab === "profile" && (
          <TasteProfileView
            profile={profile}
            onSelectMovie={setSelectedMovie}
            onToggleWatchlist={handleToggleWatchlist}
            onRate={handleRate}
            onOpenOnboarding={() => setShowOnboarding(true)}
          />
        )}
      </main>

      <OnboardingModal
        isOpen={showOnboarding}
        movies={allMovies}
        onClose={() => setShowOnboarding(false)}
        onComplete={handleOnboardingComplete}
      />

      <MovieDetailModal
        movie={selectedMovie}
        onClose={() => setSelectedMovie(null)}
        onSelectMovie={setSelectedMovie}
        onToggleWatchlist={handleToggleWatchlist}
        onRate={handleRate}
      />

      <AuthModal
        isOpen={showAuth}
        onClose={() => setShowAuth(false)}
        onSuccess={async (u) => {
          setUser(u);
          await refreshAll();
        }}
      />
    </div>
  );
}
