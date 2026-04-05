/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        "dark-bg": "#0a0e27",
        "dark-secondary": "#0f1419",
        "dark-border": "#1e2329",
      },
    },
  },
  plugins: [],
};
