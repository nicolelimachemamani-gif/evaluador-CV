import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // En desarrollo, las llamadas a /api van al backend de FastAPI.
    proxy: { '/api': 'http://localhost:8000' },
  },
})
