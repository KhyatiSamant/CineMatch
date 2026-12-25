"use client";

import { useState } from "react";
import { Check, Sparkles, X } from "lucide-react";
import { Movie } from "@/lib/types";

interface OnboardingModalProps {
  isOpen: boolean;
  movies: Movie[];
  onClose: () => void;
  onComplete: (selectedIds: number[]) => Promise<void>;
}

export function OnboardingModal({
  isOpen,
  movies,
  onClose,
  onComplete,
}: OnboardingModalProps) {
  const [selected, setSelected] = useState<number[]>([]);
  const [submitting, setSubmitting] = useState(false);

  if (!isOpen) return null;

  const toggle = (id: number) => {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const handleSubmit = async () => {
    if (selected.length < 3) return;
    setSubmitting(true);
    try {
      await onComplete(selected);
      setSelected([]);
      onClose();
    } finally {
      setSubmitting(false);
    }
  };

  const featured = movies.slice(0, 18);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-md">
      <div className="relative flex max-h-[90vh] w-full max-w-4xl flex-col overflow-hidden rounded-3xl border border-cinema-border bg-cinema-surface shadow-2xl">
        {/* Header */}
        <div className="flex items-start justify-between border-b border-cinema-border p-6">
          <div>
            <div className="inline-flex items-center gap-1.5 rounded-full bg-rose-500/15 px-3 py-1 text-xs font-semibold text-rose-400">
              <Sparkles className="h-3.5 w-3.5" />
              Taste Calibration
            </div>
            <h2 className="mt-2 text-2xl font-bold text-white">
              Pick at least 3 movies you love
            </h2>
            <p className="mt-1 text-sm text-zinc-400">
              CineMatch uses your picks to immediately seed both Content-Based and
              Collaborative Filtering vectors.
            </p>
          </div>
          <button
            onClick={onClose}
            className="rounded-xl p-2 text-zinc-400 hover:bg-zinc-800 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Grid */}
        <div className="grid flex-1 grid-cols-2 gap-3 overflow-y-auto p-6 sm:grid-cols-3 md:grid-cols-4">
          {featured.map((movie) => {
            const isSelected = selected.includes(movie.id);
            return (
              <button
                key={movie.id}
                onClick={() => toggle(movie.id)}
                className={`relative flex flex-col justify-between rounded-2xl border p-3.5 text-left transition ${
                  isSelected
                    ? "border-rose-500 bg-rose-500/15 ring-2 ring-rose-500/40"
                    : "border-cinema-border bg-cinema-card hover:border-zinc-500"
                }`}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="text-[11px] font-medium text-zinc-400">
                    {movie.year}
                  </span>
                  <div
                    className={`flex h-5 w-5 items-center justify-center rounded-full border ${
                      isSelected
                        ? "border-rose-500 bg-rose-500 text-white"
                        : "border-zinc-600"
                    }`}
                  >
                    {isSelected && <Check className="h-3.5 w-3.5" />}
                  </div>
                </div>
                <div className="mt-4">
                  <h4 className="text-sm font-bold text-white">{movie.title}</h4>
                  <p className="mt-1 text-[11px] text-zinc-400">
                    {movie.genres.slice(0, 2).join(" • ")}
                  </p>
                </div>
              </button>
            );
          })}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between border-t border-cinema-border bg-cinema-bg/70 px-6 py-4">
          <span className="text-sm text-zinc-400">
            Selected:{" "}
            <strong className="text-white">{selected.length}</strong> / 3 minimum
          </span>
          <div className="flex items-center gap-3">
            <button
              onClick={onClose}
              className="rounded-xl px-4 py-2 text-sm font-medium text-zinc-400 hover:text-white"
            >
              Skip for now
            </button>
            <button
              disabled={selected.length < 3 || submitting}
              onClick={handleSubmit}
              className="rounded-xl bg-rose-600 px-5 py-2 text-sm font-semibold text-white shadow-lg shadow-rose-600/25 transition hover:bg-rose-500 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {submitting ? "Calibrating..." : "Build My Recommendations"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
