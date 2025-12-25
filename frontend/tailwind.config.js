/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        grammar: '#4A90E2',
        punctuation: '#7ED321',
        typo: '#E24D42',
        paragraph: '#9B5DE5',
      }
    },
  },
  plugins: [],
}
