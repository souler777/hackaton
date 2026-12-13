/** Route guard: public pages, onboarding order, and role-only cabinets. */
const PUBLIC = ['/', '/auth/login', '/auth/register', '/auth/magic']

export default defineNuxtRouteMiddleware((to) => {
  const auth = useAuthStore()
  const path = to.path.replace(/\/+$/, '') || '/'

  if (path.startsWith('/developers/') || path.startsWith('/reviews/')) return // public profile and code review reports
  if (PUBLIC.includes(path)) {
    if (auth.isAuthenticated && path !== '/' && path !== '/auth/magic') return navigateTo(auth.homePath)
    return
  }
  if (!auth.isAuthenticated) return navigateTo({ path: '/auth/login', query: { next: to.fullPath } })

  if (path.startsWith('/onboarding')) {
    const afterFormat = ['/onboarding/done', '/onboarding/skills', '/onboarding/review', '/onboarding/gosuslugi']
    if (auth.onboardingDone && !afterFormat.includes(path)) {
      return navigateTo(auth.homePath)
    }
    return
  }
  if (!auth.onboardingDone) return navigateTo(auth.nextOnboardingStep)

  if (path.startsWith('/entrepreneur') && auth.role !== 'entrepreneur') return navigateTo(auth.homePath)
  if (path.startsWith('/developer') && auth.role !== 'developer') return navigateTo(auth.homePath)
})
