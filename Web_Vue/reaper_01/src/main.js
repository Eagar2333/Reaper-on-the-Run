import { createApp } from 'vue'

const lang = import.meta.env.VITE_LANG || 'en'

const modules = {
  en: () => import('./App_en.vue'),
  zh: () => import('./App_zh.vue'),
}

const loader = modules[lang] || modules.en
loader().then(({ default: App }) => {
  createApp(App).mount('#app')
})
