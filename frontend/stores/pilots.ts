import { defineStore } from 'pinia'
import type { DemoReviewResponse, Key, Pilot, PilotWeeklyResponse, SimilarPilot } from '~/types/models'

/** Work (pilots in the API) for both roles: entrepreneur starts / confirms / fails, developer submits. */
export const usePilotsStore = defineStore('pilots', {
  state: () => ({
    items: [] as Pilot[],
    loaded: false,
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((p) => p.id === id),
    forTask: (s) => (taskId: string) => s.items.filter((p) => p.taskId === taskId),
    running: (s) => s.items.filter((p) => p.status === 'active' || p.status === 'awaiting_confirm'),
  },
  actions: {
    upsert(p: Pilot) {
      const i = this.items.findIndex((x) => x.id === p.id)
      if (i >= 0) this.items[i] = p
      else this.items.unshift(p)
      return p
    },
    async fetchAll() {
      this.items = await api<Pilot[]>('/pilots')
      this.loaded = true
      return this.items
    },
    /** start work with a developer (agreed in the chat) */
    async create(body: { taskId: string; developerId: string; kpi?: string }) {
      return this.upsert(await api<Pilot>('/pilots', { method: 'POST', body }))
    },
    async submit(id: string) {
      return this.upsert(await api<Pilot>(`/pilots/${id}/submit`, { method: 'POST' }))
    },
    async confirm(id: string) {
      const res = await api<{ pilot: Pilot; key: Key | null }>(`/pilots/${id}/confirm`, { method: 'POST' })
      this.upsert(res.pilot)
      return res
    },
    async fail(id: string) {
      return this.upsert(await api<Pilot>(`/pilots/${id}/fail`, { method: 'POST' }))
    },
    weekly(pilotId: string) {
      return api<PilotWeeklyResponse>('/ai/pilot-weekly', { method: 'POST', body: { pilotId } })
    },
    demoReview(pilotId: string, demoText: string, demoUrl?: string) {
      return api<DemoReviewResponse>('/ai/demos/review', {
        method: 'POST',
        body: { pilotId, demoText, demoUrl: demoUrl || null },
      })
    },
    demoPreflight(taskId: string, demoText: string) {
      return api<DemoReviewResponse>('/ai/demos/preflight', { method: 'POST', body: { taskId, demoText } })
    },
    similar(taskId: string) {
      return api<{ items: SimilarPilot[] }>('/ai/similar-pilots', { method: 'POST', body: { taskId } })
    },
  },
})
