import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        cinema: {
          bg: "#09090f",
          surface: "#12121c",
          card: "#181826",
          border: "#27273a",
          accent: "#e11d48",
          gold: "#f59e0b",
        },
      },
    },
  },
  plugins: [],
};
export default config;
