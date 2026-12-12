export default defineNuxtPlugin(async () => {
  const auth = useAuthStore()
  auth.hydrate()
  if (auth.accessToken) {
    try {
      await auth.fetchMe()
    } catch (e) {
      // offline: keep the cached user; a dead session already logged out inside api()
      if (e instanceof ApiError && e.status === 401) auth.logout()
    }
  }
  auth.ready = true
})
