"use client";

import { Film, Search, Sparkles, User as UserIcon, Bookmark, LogOut } from "lucide-react";
import { User } from "@/lib/types";

export type ActiveTab = "discover" | "browse" | "profile";

interface NavbarProps {
  activeTab: ActiveTab;
  onTabChange: (tab: ActiveTab) => void;
  searchQuery: string;
  onSearchChange: (q: string) => void;
  user: User | null;
  ratedCount: number;
  onOpenOnboarding: () => void;
  onOpenAuth: () => void;
  onLogout: () => void;
}

export function Navbar({
  activeTab,
  onTabChange,
  searchQuery,
  onSearchChange,
  user,
  ratedCount,
  onOpenOnboarding,
  onOpenAuth,
  onLogout,
}: NavbarProps) {
  return (
    <header className="sticky top-0 z-40 border-b border-cinema-border/80 bg-cinema-bg/85 backdrop-blur-xl">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3.5 sm:px-6">
        {/* Brand */}
        <button
          onClick={() => onTabChange("discover")}
          className="flex items-center gap-2.5 text-left transition hover:opacity-90"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-rose-500 to-amber-500 shadow-lg shadow-rose-500/20">
            <Film className="h-5 w-5 text-white" />
          </div>
          <div>
            <span className="text-lg font-bold tracking-tight text-white">
              Cine<span className="text-rose-500">Match</span>
            </span>
            <p className="hidden text-[11px] text-zinc-400 sm:block">
              Hybrid AI Film Discovery
            </p>
          </div>
        </button>

        {/* Navigation Tabs */}
        <nav className="flex items-center gap-1 rounded-xl bg-cinema-surface p-1 border border-cinema-border">
          <button
            onClick={() => onTabChange("discover")}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              activeTab === "discover"
                ? "bg-rose-600 text-white shadow"
                : "text-zinc-400 hover:text-white"
            }`}
          >
            <Sparkles className="h-4 w-4" />
            For You
          </button>
          <button
            onClick={() => onTabChange("browse")}
            className={`rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              activeTab === "browse"
                ? "bg-rose-600 text-white shadow"
                : "text-zinc-400 hover:text-white"
            }`}
          >
            Explore All
          </button>
          <button
            onClick={() => onTabChange("profile")}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm font-medium transition ${
              activeTab === "profile"
                ? "bg-rose-600 text-white shadow"
                : "text-zinc-400 hover:text-white"
            }`}
          >
            <Bookmark className="h-4 w-4" />
            My Taste
            {ratedCount > 0 && (
              <span className="ml-0.5 rounded-full bg-white/15 px-1.5 py-0.5 text-[11px] font-semibold">
                {ratedCount}
              </span>
            )}
          </button>
        </nav>

        {/* Search & User */}
        <div className="flex flex-1 items-center justify-end gap-2.5 sm:flex-initial">
          <div className="relative w-full sm:w-56 md:w-64">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => {
                onSearchChange(e.target.value);
                if (e.target.value.trim() && activeTab !== "browse") {
                  onTabChange("browse");
                }
              }}
              placeholder="Search title, director, cast..."
              className="w-full rounded-xl border border-cinema-border bg-cinema-surface py-1.5 pl-9 pr-3 text-sm text-zinc-100 placeholder-zinc-500 outline-none transition focus:border-rose-500/70 focus:ring-2 focus:ring-rose-500/20"
            />
          </div>

          <button
            onClick={onOpenOnboarding}
            className="hidden rounded-xl border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs font-semibold text-amber-300 transition hover:bg-amber-500/20 md:inline-flex md:items-center md:gap-1.5"
          >
            <Sparkles className="h-3.5 w-3.5" />
            Tune Taste
          </button>

          {user && !user.is_guest ? (
            <div className="flex items-center gap-2 rounded-xl border border-cinema-border bg-cinema-surface px-2.5 py-1.5 text-xs">
              <UserIcon className="h-3.5 w-3.5 text-rose-400" />
              <span className="max-w-[90px] truncate font-medium text-zinc-200">
                {user.username}
              </span>
              <button
                onClick={onLogout}
                title="Sign out"
                className="text-zinc-400 hover:text-white"
              >
                <LogOut className="h-3.5 w-3.5" />
              </button>
            </div>
          ) : (
            <button
              onClick={onOpenAuth}
              className="rounded-xl border border-cinema-border bg-cinema-surface px-3 py-1.5 text-xs font-medium text-zinc-200 transition hover:border-zinc-500 hover:text-white"
            >
              Sign In
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
