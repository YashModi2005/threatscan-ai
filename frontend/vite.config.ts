import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [
    tailwindcss(),
    react(),
  ],
  server: {
    port: 5200,          // Fixed port — avoids conflict with other Vite projects
    strictPort: true,    // Fail clearly if 5200 is taken (don't silently jump to 5201)
    proxy: {
      // All /api calls from the browser go through Vite → backend
      // This means same-origin — CORS never comes into play
      '/api': {
        target: 'http://127.0.0.1:8500',
        changeOrigin: true,
        secure: false,
      }
    }
  }
})
