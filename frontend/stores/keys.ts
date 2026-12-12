import { defineStore } from 'pinia'
import type { Key } from '~/types/models'

/** Keys on pain: granted only by the server on pilot confirm (14 days, cannot be bought or transferred). */
export const useKeysStore = defineStore('keys', {
  state: () => ({
    mine: [] as Key[],
    /** map of all active keys (GET /keys) — for public profiles */
    active: [] as Key[],
    loaded: false,
  }),
  getters: {
    myActive: (s) => s.mine.filter((k) => !k.revoked && k.daysLeft > 0),
    myHistory: (s) => s.mine.filter((k) => k.revoked || k.daysLeft <= 0),
    activeFor: (s) => (developerId: string) => s.active.filter((k) => k.holderDeveloperId === developerId),
  },
  actions: {
    async fetchMine() {
      this.mine = await api<Key[]>('/keys/me')
      this.loaded = true
      return this.mine
    },
    async fetchActive() {
      this.active = await api<Key[]>('/keys')
      return this.active
    },
    replace(key: Key) {
      const i = this.mine.findIndex((k) => k.id === key.id)
      if (i >= 0) this.mine[i] = key
    },
    async touch(id: string) {
      const key = await api<Key>(`/keys/${id}/touch`, { method: 'POST' })
      this.replace(key)
      return key
    },
    async revoke(id: string) {
      const key = await api<Key>(`/keys/${id}/revoke`, { method: 'POST' })
      this.replace(key)
      return key
    },
  },
})
