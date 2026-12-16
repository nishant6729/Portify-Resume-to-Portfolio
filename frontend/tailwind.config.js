/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        cream: "#FAF7F2",
        ink: "#17141F",
        muted: "#6B6478",
        violet: { DEFAULT: "#6C4CF1", dark: "#5538D6", soft: "#EFEAFF" },
        coral: "#FF7A59",
        line: "#E8E1D5",
      },
      fontFamily: {
        display: ["Fraunces", "Georgia", "serif"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      boxShadow: {
        card: "0 18px 45px rgba(23,20,31,0.08)",
        lift: "0 24px 60px rgba(108,76,241,0.18)",
      },
    },
  },
  plugins: [],
};
