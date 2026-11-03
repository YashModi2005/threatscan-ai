/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        graphite: '#12151C',
        panel: '#1B1F2A',
        'panel-border': '#2A3040',
        'signal-blue': '#4C7EFF',
        'signal-blue-hover': '#3B6BE6',
        'risk-low': '#4CAF7D',
        'risk-medium': '#E0A83E',
        'risk-high': '#E0533D',
      },
      fontFamily: {
        sans: ['Inter', 'Manrope', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', '"IBM Plex Mono"', 'monospace'],
      },
      boxShadow: {
        'glow-blue': '0 0 20px rgba(76, 126, 255, 0.25)',
        'glow-low': '0 0 20px rgba(76, 175, 125, 0.25)',
        'glow-medium': '0 0 20px rgba(224, 168, 62, 0.25)',
        'glow-high': '0 0 20px rgba(224, 83, 61, 0.25)',
      }
    },
  },
  plugins: [],
}
