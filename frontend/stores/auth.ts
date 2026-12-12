import { defineStore } from 'pinia'
import type { UserRole, WorkFormat } from '~/types/models'
import { ApiError } from '~/composables/useApi'

const STORAGE_KEY = 'kluch-auth'

type AuthState = {
  id: string
  email: string
  displayName: string
  role: UserRole | null
  workFormat: WorkFormat | null
  companyVerified: boolean
  isAuthenticated: boolean
}

type ApiUser = {
  id: string
  email: string
  displayName: string
  role: UserRole | null
  workFormat: WorkFormat | null
  companyVerified: boolean
}

type AuthResponse = {
  accessToken: string
  refreshToken: string
  user: ApiUser
}

function load(): AuthState | null {
  if (!import.meta.client) return null
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as AuthState) : null
  } catch {
    return null
  }
}

function applyUser(state: AuthState, user: ApiUser) {
  state.id = user.id
  state.email = user.email
  state.displayName = user.displayName || user.email.split('@')[0]
  state.role = user.role
  state.workFormat = user.workFormat
  state.companyVerified = Boolean(user.companyVerified)
  state.isAuthenticated = true
}

/**
 * Auth against live API (NUXT_PUBLIC_API_BASE).
 */
export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    id: '',
    email: '',
    displayName: '',
    role: null,
    workFormat: null,
    companyVerified: false,
    isAuthenticated: false,
  }),
  getters: {
    isEntrepreneur: (s) => s.role === 'entrepreneur',
    isDeveloper: (s) => s.role === 'developer',
    homePath: (s) => {
      if (s.role === 'developer') return '/developer/orders'
      if (s.role === 'entrepreneur') return '/entrepreneur/tasks'
      return '/onboarding/role'
    },
    onboardingDone: (s) =>
      Boolean(s.role && s.workFormat && (s.workFormat === 'solo' || s.companyVerified)),
  },
  actions: {
    hydrate() {
      const saved = load()
      if (!saved) return
      Object.assign(this, saved)
    },
    persist() {
      if (!import.meta.client) return
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          id: this.id,
          email: this.email,
          displayName: this.displayName,
          role: this.role,
          workFormat: this.workFormat,
          companyVerified: this.companyVerified,
          isAuthenticated: this.isAuthenticated,
        }),
      )
    },
    applyFromApi(user: ApiUser) {
      applyUser(this, user)
      this.persist()
    },
    async register(email: string, password: string, displayName: string) {
      const { api, setTokens } = useApi()
      const res = await api<AuthResponse>('/auth/register', {
        method: 'POST',
        body: { email, password, displayName: displayName || '' },
        auth: false,
      })
      setTokens(res.accessToken, res.refreshToken)
      this.applyFromApi(res.user)
    },
    async login(email: string, password: string) {
      const { api, setTokens } = useApi()
      const res = await api<AuthResponse>('/auth/login', {
        method: 'POST',
        body: { email, password },
        auth: false,
      })
      setTokens(res.accessToken, res.refreshToken)
      this.applyFromApi(res.user)
    },
    async fetchMe() {
      const { api, getTokens } = useApi()
      if (!getTokens().accessToken) return null
      try {
        const user = await api<ApiUser>('/auth/me')
        this.applyFromApi(user)
        return user
      } catch (e) {
        if (e instanceof ApiError && e.status === 401) {
          this.logout()
        }
        return null
      }
    },
    async syncOnboarding() {
      if (!this.role || !this.workFormat) return
      const { api } = useApi()
      const user = await api<ApiUser>('/auth/me/onboarding', {
        method: 'PATCH',
        body: {
          role: this.role,
          workFormat: this.workFormat,
          companyVerified: this.companyVerified,
        },
      })
      this.applyFromApi(user)
    },
    setRole(role: UserRole) {
      this.role = role
      this.persist()
    },
    setWorkFormat(format: WorkFormat) {
      this.workFormat = format
      if (format === 'solo') this.companyVerified = false
      this.persist()
    },
    setVerified(value: boolean) {
      this.companyVerified = value
      this.persist()
    },
    setDisplayName(name: string) {
      this.displayName = name
      this.persist()
    },
    logout() {
      const { clearTokens } = useApi()
      clearTokens()
      this.$reset()
      if (import.meta.client) localStorage.removeItem(STORAGE_KEY)
    },
  },
})
