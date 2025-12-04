/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: "#2563eb", // azul principal
        success: "#16a34a",
        warning: "#facc15",
        error: "#dc2626",
        background: "#f8fafc",
      },
    },
  },
  plugins: [],
}
