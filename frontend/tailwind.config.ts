import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./hooks/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0f1629",
        night: "#cfdaf4",
        cream: "#0f1629",
        mist: "#dde8f8",
        panel: "#eef4fd",
        line: "rgba(15, 22, 50, 0.09)",
        sunrise: "#2563eb",
        coral: "#ea580c",
        mint: "#10b981",
        violet: "#7c3aed",
        accent: "#2563eb",
        primary: "#2563eb",
        "blue-soft": "#dbeafe",
        "violet-soft": "#ede9fe",
        "mint-soft": "#d1fae5",
        "ink-muted": "#4a5578",
        "ink-soft": "#8494b0"
      },
      fontFamily: {
        sans: ["var(--font-space-mono)", "Space Mono", "ui-monospace", "SFMono-Regular", "monospace"],
        serif: ["var(--font-playfair)", "Playfair Display", "ui-serif", "Georgia", "serif"]
      },
      boxShadow: {
        soft: "0 1px 3px rgba(15, 22, 50, 0.07), 0 4px 16px rgba(15, 22, 50, 0.05)",
        warm: "0 12px 32px rgba(37, 99, 235, 0.20)",
        glass: "inset 0 1px 0 rgba(255,255,255,.6), 0 18px 48px rgba(15,22,50,.12)"
      },
      backgroundImage: {
        "cinema-radial":
          "linear-gradient(135deg, #dde8f8 0%, #eef4fd 48%, #cfdaf4 100%)",
        "warm-surface": "linear-gradient(135deg, rgba(238,244,253,.98), rgba(219,234,254,.92))"
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-10px)" }
        },
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" }
        }
      },
      animation: {
        float: "float 5s ease-in-out infinite",
        shimmer: "shimmer 2.2s linear infinite"
      }
    }
  },
  plugins: []
};

export default config;
