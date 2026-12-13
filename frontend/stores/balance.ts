import { defineStore } from 'pinia'

const key = (id: string) => `splav-balance:${id}`

/** Account balance shown in the cabinet menu. Kept per user on this device. */
export const useBalanceStore = defineStore('balance', {
  state: () => ({
    amount: 0,
    ownerId: '',
  }),
  actions: {
    hydrate(userId: string) {
      if (!import.meta.client || !userId || this.ownerId === userId) return
      this.ownerId = userId
      const raw = localStorage.getItem(key(userId))
      const n = raw ? Number(raw) : 0
      this.amount = Number.isFinite(n) && n > 0 ? Math.round(n) : 0
    },
    add(userId: string, rub: number) {
      if (!userId || rub <= 0) return
      this.hydrate(userId)
      this.amount += Math.round(rub)
      if (import.meta.client) localStorage.setItem(key(userId), String(this.amount))
    },
  },
})
