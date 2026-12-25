import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CineMatch — Hybrid Movie Recommendation Engine",
  description:
    "Discover your next favorite film with explainable Content-Based & Collaborative Filtering recommendations.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-cinema-bg text-zinc-100 antialiased selection:bg-rose-600/40">
        {children}
      </body>
    </html>
  );
}
