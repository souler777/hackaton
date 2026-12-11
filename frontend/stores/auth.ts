import { defineStore } from 'pinia'
import type { UserRole, WorkFormat } from '~/types/models'

/**
 * [Customer] writes during onboarding.
 * [Dev] read-only.
 */
export const useAuthStore = defineStore('auth', {
  state: () => ({
    role: null as UserRole | null,
    workFormat: null as WorkFormat | null,
    companyVerified: false,
    displayName: '' as string,
  }),
  getters: {
    isEntrepreneur: (s) => s.role === 'entrepreneur',
    isDeveloper: (s) => s.role === 'developer',
  },
  actions: {
    setRole(role: UserRole) {
      this.role = role
    },
    setWorkFormat(format: WorkFormat) {
      this.workFormat = format
    },
    setVerified(value: boolean) {
      this.companyVerified = value
    },
    setDisplayName(name: string) {
      this.displayName = name
    },
    reset() {
      this.role = null
      this.workFormat = null
      this.companyVerified = false
      this.displayName = ''
    },
  },
})
