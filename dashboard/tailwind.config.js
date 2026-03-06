/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        'primary': '#0ea5e9',
        'secondary': '#06b6d4',
      }
    },
  },
  darkMode: 'class',
  plugins: [],
}
