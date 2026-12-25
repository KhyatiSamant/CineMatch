import {
  Movie,
  Recommendation,
  RecommendationListResponse,
  TasteProfile,
  TokenResponse,
  User,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

const TOKEN_KEY = "cinematch_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(init.headers || {});
  if (!headers.has("Content-Type") && init.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) detail = String(err.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

export const api = {
  createGuest: () => apiFetch<TokenResponse>("/api/auth/guest", { method: "POST" }),
  register: (username: string, password: string) =>
    apiFetch<TokenResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  login: (username: string, password: string) =>
    apiFetch<TokenResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    }),
  me: () => apiFetch<User>("/api/auth/me"),

  getGenres: () => apiFetch<string[]>("/api/movies/genres"),
  getMovies: (params?: { q?: string; genre?: string; sort?: string; limit?: number }) => {
    const qs = new URLSearchParams();
    if (params?.q) qs.set("q", params.q);
    if (params?.genre && params.genre !== "All") qs.set("genre", params.genre);
    if (params?.sort) qs.set("sort", params.sort);
    if (params?.limit) qs.set("limit", String(params.limit));
    const query = qs.toString();
    return apiFetch<Movie[]>(`/api/movies${query ? `?${query}` : ""}`);
  },
  getSimilarMovies: (movieId: number, limit = 6) =>
    apiFetch<Recommendation[]>(`/api/movies/${movieId}/similar?limit=${limit}`),

  getRecommendations: (params?: {
    alpha?: number | null;
    genre?: string;
    limit?: number;
    seedIds?: number[];
  }) => {
    const qs = new URLSearchParams();
    if (params?.alpha !== undefined && params?.alpha !== null) {
      qs.set("alpha", String(params.alpha));
    }
    if (params?.genre && params.genre !== "All") qs.set("genre", params.genre);
    if (params?.limit) qs.set("limit", String(params.limit));
    if (params?.seedIds?.length) qs.set("seed_ids", params.seedIds.join(","));
    const query = qs.toString();
    return apiFetch<RecommendationListResponse>(
      `/api/recommendations${query ? `?${query}` : ""}`
    );
  },

  rateMovie: (movieId: number, rating: number) =>
    apiFetch<{ status: string }>("/api/user/ratings", {
      method: "POST",
      body: JSON.stringify({ movie_id: movieId, rating }),
    }),
  deleteRating: (movieId: number) =>
    apiFetch<{ status: string }>(`/api/user/ratings/${movieId}`, { method: "DELETE" }),
  seedMovies: (movieIds: number[]) =>
    apiFetch<{ status: string; seeded_count: number }>("/api/user/seed", {
      method: "POST",
      body: JSON.stringify({ movie_ids: movieIds, rating: 5.0 }),
    }),
  toggleWatchlist: (movieId: number) =>
    apiFetch<{ in_watchlist: boolean; movie_id: number }>(
      `/api/user/watchlist/${movieId}`,
      { method: "POST" }
    ),
  getProfile: () => apiFetch<TasteProfile>("/api/user/profile"),
};
