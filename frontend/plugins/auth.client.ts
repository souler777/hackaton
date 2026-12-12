export default defineNuxtPlugin(async () => {
  const auth = useAuthStore()
  auth.hydrate()
  const { getTokens } = useApi()
  if (getTokens().accessToken) {
    await auth.fetchMe()
  }
})
