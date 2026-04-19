import { createSSRApp } from 'vue'
import App from './App.vue'

// Import crypto polyfill for HBuilderX build
import './utils/crypto-polyfill.js'

export function createApp() {
  const app = createSSRApp(App)
  return {
    app
  }
}
