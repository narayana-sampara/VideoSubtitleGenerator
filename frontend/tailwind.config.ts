import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./hooks/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#10131b",
        night: "#151922",
        cream: "#fff7ec",
        mist: "#f6efe4",
        panel: "#f8f3eb",
        line: "#e6dacb",
        sunrise: "#ffb36c",
        coral: "#ff7b6b",
        mint: "#74e6c8",
        violet: "#a995ff",
        accent: "#ff9d66",
        primary: "#ff9d66"
      },
      fontFamily: {
        sans: ["var(--font-inter)", "Inter", "ui-sans-serif", "system-ui", "sans-serif"]
      },
      boxShadow: {
        soft: "0 24px 70px rgba(16, 19, 27, 0.20)",
        warm: "0 18px 48px rgba(255, 157, 102, 0.28)",
        glass: "inset 0 1px 0 rgba(255,255,255,.15), 0 20px 70px rgba(0,0,0,.28)"
      },
      backgroundImage: {
        "cinema-radial":
          "radial-gradient(circle at 20% 10%, rgba(255,179,108,.32), transparent 28%), radial-gradient(circle at 88% 18%, rgba(116,230,200,.18), transparent 26%), radial-gradient(circle at 54% 82%, rgba(169,149,255,.18), transparent 30%), linear-gradient(135deg, #10131b 0%, #191620 45%, #201914 100%)",
        "warm-surface": "linear-gradient(135deg, rgba(255,247,236,.96), rgba(246,239,228,.92))"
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
