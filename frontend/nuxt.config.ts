// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: false },
  // Every screen behind the landing is per-user data with tokens in localStorage — render on the client.
  ssr: false,
  modules: ['@pinia/nuxt'],
  css: ['~/assets/css/fonts.css', '~/assets/css/main.css'],
  runtimeConfig: {
    public: {
      // Override with NUXT_PUBLIC_API_BASE (e.g. http://localhost:8000/api/v1 for a local backend).
      apiBase: 'https://www.dartyr.fun/sintez/api/v1',
    },
  },
  app: {
    pageTransition: { name: 'page', mode: 'out-in' },
    layoutTransition: { name: 'layout', mode: 'out-in' },
    head: {
      htmlAttrs: { lang: 'ru' },
      title: 'Ключ',
      meta: [
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        { name: 'theme-color', content: '#f7f7f5' },
        {
          name: 'description',
          content: 'Ключ — AI-платформа: бизнес описывает боль и KPI, разработчик доказывает результат пилотом и получает ключ на боль.',
        },
      ],
      link: [
        // fonts are self-hosted (assets/css/fonts.css): no third-party request, works on a slow network
        { rel: 'preload', href: '/fonts/unbounded-cyrillic-2.woff2', as: 'font', type: 'font/woff2', crossorigin: '' },
        { rel: 'preload', href: '/fonts/manrope-cyrillic-0.woff2', as: 'font', type: 'font/woff2', crossorigin: '' },
      ],
    },
  },
})
