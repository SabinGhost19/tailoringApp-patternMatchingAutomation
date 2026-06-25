import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// The build output goes straight into backend/static so a single Flask process
// can serve the SPA in production. In dev, Vite serves the UI and proxies /api
// to Flask, so requests are same-origin and no CORS config is needed.
export default defineConfig({
  plugins: [vue()],
  build: {
    outDir: '../backend/static',
    emptyOutDir: true,
  },
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:5000',
    },
  },
})
