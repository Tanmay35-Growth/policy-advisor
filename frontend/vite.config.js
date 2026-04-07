import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Vite configuration for React development
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,  // Default Vite dev server port
    open: true   // Automatically open browser on start
  }
})
