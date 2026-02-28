import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const isMock = mode === 'mock'
  return {
    plugins: [vue()],
    server: {
      proxy: isMock
        ? undefined
        : {
            '/api': {
              target: 'http://localhost:8080',
              changeOrigin: true
            }
          }
    }
  }
})
