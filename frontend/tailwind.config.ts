import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0A1628",
        surface: "#0F1E35",
        border: "#1E3A5F",
        primary: "#0D9488",
        "primary-glow": "#14B8A6",
        text: "#F9FAFB",
        muted: "#6B7280",
        "green-tier": "#10B981",
        "yellow-tier": "#F59E0B",
        "red-tier": "#EF4444",
        "cyber-blue": "#0EA5E9",
      },
      animation: {
        heartbeat: "heartbeat 1.5s ease-in-out infinite",
        "glow-pulse": "glow-pulse 2s ease-in-out infinite",
        "scan-line": "scan-line 3s linear infinite",
        "fade-in": "fade-in 0.5s ease-out",
      },
      keyframes: {
        heartbeat: {
          "0%, 100%": { transform: "scale(1)" },
          "50%": { transform: "scale(1.05)" },
        },
        "glow-pulse": {
          "0%, 100%": { opacity: "0.4", boxShadow: "0 0 20px rgba(13,148,136,0.3)" },
          "50%": { opacity: "1", boxShadow: "0 0 40px rgba(13,148,136,0.6)" },
        },
        "scan-line": {
          "0%": { top: "0%" },
          "100%": { top: "100%" },
        },
        "fade-in": {
          "0%": { opacity: "0" },
          "100%": { opacity: "1" },
        },
      },
    },
  },
  plugins: [],
};

export default config;