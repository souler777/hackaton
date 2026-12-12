import { defineStore } from 'pinia'
import type { AppNotification } from '~/types/models'

let timer: ReturnType<typeof setInterval> | null = null

/** Notifications for the current user, polled while a cabinet layout is open. */
export const useNotificationsStore = defineStore('notifications', {
  state: () => ({
    items: [] as AppNotification[],
    loaded: false,
  }),
  getters: {
    unread: (s) => s.items.filter((n) => !n.read).length,
  },
  actions: {
    async fetch() {
      try {
        const list = await api<AppNotification[]>('/notifications')
        this.items = [...list].sort((a, b) => b.createdAt.localeCompare(a.createdAt))
        this.loaded = true
      } catch {
        /* polling must never break the page */
      }
      return this.items
    },
    async markRead(id: string) {
      const n = this.items.find((x) => x.id === id)
      if (!n || n.read) return
      n.read = true
      try {
        await api(`/notifications/${id}/read`, { method: 'POST' })
      } catch (e) {
        n.read = false
        throw e
      }
    },
    async markAll() {
      await Promise.allSettled(this.items.filter((n) => !n.read).map((n) => this.markRead(n.id)))
    },
    startPolling(ms = 30000) {
      this.fetch()
      if (timer) return
      timer = setInterval(() => {
        if (document.visibilityState === 'visible') this.fetch()
      }, ms)
    },
    stopPolling() {
      if (timer) clearInterval(timer)
      timer = null
    },
  },
})
