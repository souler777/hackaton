import { defineStore, getActivePinia } from 'pinia'
import type { AuthResponse, MagicLinkSent, ProfilePatch, User, UserRole, WorkFormat } from '~/types/models'

const STORAGE_KEY = 'splav-auth'

type Saved = { accessToken: string; refreshToken: string; user: User | null }

function load(): Saved | null {
  if (!import.meta.client) return null
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as Saved) : null
  } catch {
    return null
  }
}

/** Session: JWT pair + current user. Source of truth is GET /auth/me. */
export const useAuthStore = defineStore('auth', {
  state: () => ({
    accessToken: '',
    refreshToken: '',
    user: null as User | null,
    /** role picked on /onboarding/role, sent to the server together with the format */
    pendingRole: null as UserRole | null,
    ready: false,
  }),
  getters: {
    isAuthenticated: (s) => Boolean(s.accessToken && s.user),
    role: (s) => s.user?.role ?? null,
    workFormat: (s) => s.user?.workFormat ?? null,
    companyVerified: (s) => Boolean(s.user?.companyVerified),
    displayName: (s) => s.user?.displayName || s.user?.email?.split('@')[0] || '',
    email: (s) => s.user?.email || '',
    /** a person's first name, or the whole company name («Северная линия») */
    firstName(): string {
      if (isCompanyName(this.displayName)) return personName(this.displayName)
      return (this.displayName || '').split(/\s+/)[0] || ''
    },
    initials(): string {
      return initialsOf(this.displayName || 'К')
    },
    /** only legal entities work on the platform; older «solo» accounts keep access */
    onboardingDone: (s) => {
      const u = s.user
      return Boolean(u?.role && u.workFormat && (u.workFormat === 'solo' || u.companyVerified))
    },
    homePath(): string {
      if (!this.isAuthenticated) return '/auth/login'
      if (!this.onboardingDone) return this.nextOnboardingStep
      return this.role === 'developer' ? '/developer' : '/entrepreneur'
    },
    nextOnboardingStep: (s) => {
      const u = s.user
      if (!u?.role) return '/onboarding/role'
      if (!u.workFormat || (u.workFormat === 'company' && !u.companyVerified)) return '/onboarding/gosuslugi'
      return '/onboarding/done'
    },
  },
  actions: {
    hydrate() {
      const saved = load()
      if (saved) {
        this.accessToken = saved.accessToken
        this.refreshToken = saved.refreshToken
        this.user = saved.user
      }
    },
    persist() {
      if (!import.meta.client) return
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({ accessToken: this.accessToken, refreshToken: this.refreshToken, user: this.user }),
      )
    },
    applySession(res: AuthResponse) {
      this.accessToken = res.accessToken
      this.refreshToken = res.refreshToken
      this.user = res.user
      this.persist()
    },
    async login(email: string, password: string) {
      this.applySession(await api<AuthResponse>('/auth/login', { method: 'POST', body: { email, password }, auth: false }))
    },
    async register(email: string, password: string, displayName: string) {
      this.applySession(
        await api<AuthResponse>('/auth/register', {
          method: 'POST',
          body: { email, password, displayName: displayName || email.split('@')[0] },
          auth: false,
        }),
      )
    },
    requestMagicLink(email: string, displayName?: string) {
      return api<MagicLinkSent>('/auth/magic-link', {
        method: 'POST',
        body: { email, displayName: displayName || null },
        auth: false,
      })
    },
    async verifyMagicLink(token: string) {
      this.applySession(await api<AuthResponse>('/auth/magic-link/verify', { method: 'POST', body: { token }, auth: false }))
    },
    async refresh(): Promise<boolean> {
      if (!this.refreshToken) return false
      try {
        const pair = await $fetch<{ accessToken: string; refreshToken: string }>('/auth/refresh', {
          baseURL: useRuntimeConfig().public.apiBase as string,
          method: 'POST',
          body: { refreshToken: this.refreshToken },
        })
        this.accessToken = pair.accessToken
        this.refreshToken = pair.refreshToken
        this.persist()
        return true
      } catch {
        return false
      }
    },
    async fetchMe() {
      if (!this.accessToken) return null
      this.user = await api<User>('/auth/me')
      this.persist()
      return this.user
    },
    async saveOnboarding(patch: { role: UserRole; workFormat?: WorkFormat | null; companyVerified?: boolean | null }) {
      this.user = await api<User>('/auth/me/onboarding', { method: 'PATCH', body: patch })
      this.pendingRole = null
      this.persist()
      return this.user
    },
    async saveProfile(patch: ProfilePatch) {
      this.user = await api<User>('/auth/me', { method: 'PATCH', body: patch })
      this.persist()
      return this.user
    },
    logout() {
      this.accessToken = ''
      this.refreshToken = ''
      this.user = null
      this.pendingRole = null
      if (import.meta.client) localStorage.removeItem(STORAGE_KEY)
      // drop cached data of the previous account
      const stores = (getActivePinia() as any)?._s as Map<string, { $reset?: () => void }> | undefined
      for (const id of ['tasks', 'developer', 'keys', 'pilots', 'notifications', 'chats']) stores?.get(id)?.$reset?.()
    },
  },
})
