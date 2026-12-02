import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev
export default defineConfig({
  devtools: {
    // Remove this `apply` property to enable devtools for build
    apply: 'serve',
  },
  plugins: [react()],
  preview: {
    allowedHosts: true
  }
})
