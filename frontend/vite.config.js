// ============================================================
// VITE CONFIG
// Tells Vite to use the Vue plugin so it understands .vue files
// Without this Vite would not know what to do with Vue components
// ============================================================
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [
    vue()
  ]
})