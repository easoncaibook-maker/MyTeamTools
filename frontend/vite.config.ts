import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  build: {
    // 打包进桌面客户端后，客户机浏览器内核可能较旧（Chrome 64+ 也要能跑）
    // 默认 'modules' = Chrome87+，会把 ?? / ?. 原样留下导致旧内核语法报错白屏
    target: ['es2015', 'chrome64', 'edge79', 'firefox60', 'safari12'],
    cssTarget: 'chrome64'
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:9002',
        changeOrigin: true
      }
    }
  }
})