import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
//import vueDevTools from 'vite-plugin-vue-devtools'
//import basicSsl from '@vitejs/plugin-basic-ssl' // for HTTPS in dev server

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    //vueDevTools(),
    //basicSsl() // enable HTTPS for dev server
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    //host: '0.0.0.0',
    // allowedHosts: ['your-tunnel-domain.example.com'], // 如需通过内网穿透访问，取消注释并填入你自己的域名
    //https: true,
    // --- ADD THIS PROXY CONFIGURATION ---
    proxy: {
      '/api': {
        target: 'http://localhost:8000', // Backend server address
        changeOrigin: true, // Needed for virtual hosted sites
        rewrite: (path) => path.replace(/^\/api/, ''), // Remove the '/api' prefix
      },
    },
    // --- END OF PROXY CONFIGURATION ---
  }
})
