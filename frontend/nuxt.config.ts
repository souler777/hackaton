// https://nuxt.com/docs/api/configuration/nuxt-config
const API_BASE = process.env.NUXT_PUBLIC_API_BASE || 'https://www.dartyr.fun/sintez/api/v1'
const API_ORIGIN = new URL(API_BASE).origin

/**
 * Security headers for every page (QA report: no CSP, no frame protection, no nosniff).
 * Scripts: only our own bundle; 'unsafe-inline' stays because Nuxt puts the runtime config into an inline
 * <script> whose hash depends on the deploy env. Network calls may go only to the API origin.
 */
const SECURITY_HEADERS = {
  'Content-Security-Policy': [
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "font-src 'self'",
    `connect-src 'self' ${API_ORIGIN}`,
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join('; '),
  'X-Frame-Options': 'DENY',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
}

export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: false },
  // Every screen behind the landing is per-user data with tokens in localStorage — render on the client.
  ssr: false,
  modules: ['@pinia/nuxt'],
  // dev keeps Vite HMR and a local API working; production gets the full set
  routeRules: process.env.NODE_ENV === 'production' ? { '/**': { headers: SECURITY_HEADERS } } : {},
  css: ['~/assets/css/fonts.css', '~/assets/css/main.css'],
  runtimeConfig: {
    public: {
      // Override with NUXT_PUBLIC_API_BASE (e.g. http://localhost:8000/api/v1 for a local backend).
      apiBase: API_BASE,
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
          content: 'Ключ — AI-платформа: компания описывает задачу и результат в цифрах, исполнитель с проверенным опытом решает её и получает ключ на такие задачи.',
        },
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico', sizes: '48x48' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
        // fonts are self-hosted (assets/css/fonts.css): no third-party request, works on a slow network
        { rel: 'preload', href: '/fonts/sf-pro-expanded.woff2', as: 'font', type: 'font/woff2', crossorigin: '' },
      ],
    },
  },
})
