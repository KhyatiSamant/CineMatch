export interface Movie {
  id: number;
  title: string;
  year: number;
  genres: string[];
  director: string;
  cast: string[];
  keywords: string[];
  overview: string;
  tagline: string;
  runtime: number;
  vote_average: number;
  popularity: number;
  accent_color: string;
  poster_url?: string | null;
  user_rating?: number | null;
  in_watchlist: boolean;
}

export interface Recommendation {
  movie: Movie;
  score: number;
  match_percent: number;
  content_score: number;
  collab_score: number;
  reason: string;
  anchor_title?: string | null;
}

export interface RecommendationListResponse {
  items: Recommendation[];
  alpha_used: number;
  mode: string;
  rated_count: number;
}

export interface User {
  id: number;
  username: string;
  is_guest: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface GenreStat {
  genre: string;
  count: number;
  avg_rating: number;
}

export interface TasteProfile {
  rated_count: number;
  watchlist_count: number;
  average_rating: number;
  top_genres: GenreStat[];
  favorite_directors: string[];
  rated_movies: Movie[];
  watchlist_movies: Movie[];
}
