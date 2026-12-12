import { defineStore } from 'pinia'
import type { UserRole, WorkFormat } from '~/types/models'

const STORAGE_KEY = 'kluch-auth'

type AuthState = {
  email: string
  displayName: string
  role: UserRole | null
  workFormat: WorkFormat | null
  companyVerified: boolean
  isAuthenticated: boolean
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

/**
 * [Customer] writes during onboarding.
 * [Dev] read-only.
 */
export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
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
    onboardingDone: (s) => Boolean(s.role && s.workFormat && (s.workFormat === 'solo' || s.companyVerified)),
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
          email: this.email,
          displayName: this.displayName,
          role: this.role,
          workFormat: this.workFormat,
          companyVerified: this.companyVerified,
          isAuthenticated: this.isAuthenticated,
        }),
      )
    },
    register(email: string, _password: string, displayName: string) {
      this.email = email
      this.displayName = displayName || email.split('@')[0]
      this.isAuthenticated = true
      this.persist()
    },
    login(email: string, _password: string) {
      this.email = email
      if (!this.displayName) this.displayName = email.split('@')[0]
      this.isAuthenticated = true
      this.persist()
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
      this.$reset()
      if (import.meta.client) localStorage.removeItem(STORAGE_KEY)
    },
  },
})
