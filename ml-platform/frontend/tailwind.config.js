/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        base: {
          950: "#0A0E14",
          900: "#0F141C",
          800: "#161C26",
          700: "#212936",
          600: "#2E3846",
        },
        signal: {
          DEFAULT: "#F2A93B",
          soft: "#F2A93B1A",
          bright: "#FFC15E",
        },
        ink: {
          100: "#F4F6F8",
          300: "#B9C2CE",
          500: "#7C8798",
        },
        good: "#4CC38A",
        bad: "#E55A5A",
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      boxShadow: {
        glass: "0 8px 32px rgba(0,0,0,0.35)",
      },
    },
  },
  plugins: [],
};
