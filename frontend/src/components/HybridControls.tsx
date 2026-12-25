"use client";

import { SlidersHorizontal, Sparkles } from "lucide-react";

interface HybridControlsProps {
  alpha: number | null;
  onAlphaChange: (alpha: number | null) => void;
  alphaUsed: number;
  mode: string;
  genres: string[];
  selectedGenre: string;
  onGenreChange: (genre: string) => void;
}

export function HybridControls({
  alpha,
  onAlphaChange,
  alphaUsed,
  mode,
  genres,
  selectedGenre,
  onGenreChange,
}: HybridControlsProps) {
  const sliderValue = alpha ?? alphaUsed;

  return (
    <section className="rounded-2xl border border-cinema-border bg-cinema-surface/90 p-4 sm:p-5">
      <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
        {/* Hybrid Blend Slider */}
        <div className="flex-1 space-y-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <SlidersHorizontal className="h-4 w-4 text-rose-400" />
              <h3 className="text-sm font-semibold text-white">
                Hybrid Engine Blend
              </h3>
              <span className="rounded-full bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-medium text-rose-300">
                {mode}
              </span>
            </div>

            <button
              onClick={() => onAlphaChange(alpha === null ? 0.5 : null)}
              className={`flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-medium transition ${
                alpha === null
                  ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                  : "bg-zinc-800 text-zinc-300 hover:bg-zinc-700"
              }`}
            >
              <Sparkles className="h-3 w-3" />
              {alpha === null ? "Auto-Blend Active" : "Reset to Auto"}
            </button>
          </div>

          <div className="flex items-center gap-3">
            <span className="w-28 text-xs text-sky-300">
              Content ({Math.round((1 - sliderValue) * 100)}%)
            </span>
            <input
              type="range"
              min={0}
              max={100}
              value={Math.round(sliderValue * 100)}
              onChange={(e) => onAlphaChange(Number(e.target.value) / 100)}
              className="h-2 flex-1 cursor-pointer appearance-none rounded-lg bg-zinc-800 accent-rose-500"
            />
            <span className="w-32 text-right text-xs text-amber-300">
              Collaborative ({Math.round(sliderValue * 100)}%)
            </span>
          </div>
        </div>
      </div>

      {/* Genre Pills */}
      <div className="mt-4 flex items-center gap-2 overflow-x-auto pb-1">
        {["All", ...genres].map((g) => (
          <button
            key={g}
            onClick={() => onGenreChange(g)}
            className={`shrink-0 rounded-full px-3.5 py-1 text-xs font-medium transition ${
              selectedGenre === g
                ? "bg-white text-zinc-950 shadow"
                : "border border-cinema-border bg-cinema-card text-zinc-300 hover:border-zinc-500 hover:text-white"
            }`}
          >
            {g}
          </button>
        ))}
      </div>
    </section>
  );
}
