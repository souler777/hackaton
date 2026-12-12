import { defineStore } from 'pinia'
import type { AiTaskReview, MatchItem, RoleSwap, Task, TaskRewriteSuggestion, TaskWrite } from '~/types/models'

/** Entrepreneur tasks (ТЗ): CRUD, AI review, publish, matching, role swaps. */
export const useTasksStore = defineStore('tasks', {
  state: () => ({
    items: [] as Task[],
    loaded: false,
    loading: false,
    reviews: {} as Record<string, AiTaskReview>,
    matches: {} as Record<string, MatchItem[]>,
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((t) => t.id === id),
    active: (s) => s.items.filter((t) => !['done', 'expired'].includes(t.status)),
  },
  actions: {
    upsert(task: Task) {
      const i = this.items.findIndex((t) => t.id === task.id)
      if (i >= 0) this.items[i] = task
      else this.items.unshift(task)
      return task
    },
    async fetchAll(force = false) {
      if (this.loaded && !force) return this.items
      this.loading = true
      try {
        this.items = await api<Task[]>('/tasks')
        this.loaded = true
      } finally {
        this.loading = false
      }
      return this.items
    },
    async fetchOne(id: string) {
      return this.upsert(await api<Task>(`/tasks/${id}`))
    },
    async create(body: TaskWrite = {}) {
      return this.upsert(await api<Task>('/tasks', { method: 'POST', body }))
    },
    async upload(file: File) {
      const form = new FormData()
      form.append('file', file)
      return this.upsert(await api<Task>('/tasks/upload', { method: 'POST', body: form }))
    },
    async patch(id: string, body: TaskWrite) {
      return this.upsert(await api<Task>(`/tasks/${id}`, { method: 'PATCH', body }))
    },
    async aiReview(id: string) {
      const review = await api<AiTaskReview>(`/tasks/${id}/ai-review`, { method: 'POST' })
      this.reviews[id] = review
      const task = this.byId(id)
      if (task) Object.assign(task, { aiFlags: review.aiFlags, unrealistic: review.unrealistic })
      return review
    },
    async publish(id: string, force = false) {
      return this.upsert(await api<Task>(`/tasks/${id}/publish`, { method: 'POST', query: force ? { force: true } : {} }))
    },
    async freeze(id: string, reason?: string) {
      return this.upsert(await api<Task>(`/tasks/${id}/freeze`, { method: 'POST', body: { reason: reason || null } }))
    },
    async unfreeze(id: string) {
      return this.upsert(await api<Task>(`/tasks/${id}/unfreeze`, { method: 'POST' }))
    },
    async fetchMatches(id: string) {
      const list = await api<MatchItem[]>(`/tasks/${id}/matches`)
      this.matches[id] = list
      return list
    },
    rewrite(taskId: string) {
      return api<{ suggestions: TaskRewriteSuggestion[] }>('/ai/task-rewrite', { method: 'POST', body: { taskId } })
    },
    /** Idempotent: returns the open swap for this pair if there is one. */
    startRoleSwap(taskId: string, developerId: string) {
      return api<RoleSwap>('/role-swaps', { method: 'POST', body: { taskId, developerId } })
    },
  },
})
