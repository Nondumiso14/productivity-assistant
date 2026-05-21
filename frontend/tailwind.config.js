// ============================================================
// TAILWIND CONFIG
// Tells Tailwind where to look for class names
// It scans these files and only includes CSS that is actually used
// ============================================================
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}