import { defineStore } from 'pinia'
import type { Task, TaskStatus } from '~/types/models'
import { mockTasks } from '~/mocks/tasks'
import { reviewTz } from '~/mocks/ai'
import { ApiError } from '~/composables/useApi'

type TaskWrite = Partial<
  Pick<Task, 'title' | 'industry' | 'pain' | 'constraints' | 'expectedResult' | 'kpi'>
>

type AiTaskReview = {
  aiFlags: string[]
  unrealistic: boolean
  hints: string[]
}

function uid() {
  return `task-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`
}

/** [Customer] — entrepreneur tasks / TZ roadmap */
export const useTasksStore = defineStore('tasks', {
  state: () => ({
    items: [] as Task[],
    draftId: null as string | null,
    loaded: false,
    usingApi: false,
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((t) => t.id === id),
    draft: (s) => s.items.find((t) => t.id === s.draftId) || null,
    forEntrepreneur: (s) => s.items,
  },
  actions: {
    async fetchAll() {
      const { api, getTokens } = useApi()
      if (!getTokens().accessToken) {
        this.items = [...mockTasks]
        this.usingApi = false
        this.loaded = true
        return this.items
      }
      try {
        const list = await api<Task[]>('/tasks')
        this.items = list
        this.usingApi = true
        this.loaded = true
        return list
      } catch {
        this.items = [...mockTasks]
        this.usingApi = false
        this.loaded = true
        return this.items
      }
    },
    async createDraft(partial: Partial<Task> = {}) {
      const payload: TaskWrite = {
        title: partial.title || '',
        industry: partial.industry || '',
        pain: partial.pain || '',
        constraints: partial.constraints || '',
        expectedResult: partial.expectedResult || '',
        kpi: partial.kpi || '',
      }

      const { api, getTokens } = useApi()
      if (getTokens().accessToken) {
        try {
          const task = await api<Task>('/tasks', { method: 'POST', body: payload })
          this.items.unshift(task)
          this.draftId = task.id
          this.usingApi = true
          return task
        } catch {
          /* fall through to local draft */
        }
      }

      const id = uid()
      const task: Task = {
        id,
        title: payload.title || '',
        industry: payload.industry || '',
        pain: payload.pain || '',
        constraints: payload.constraints || '',
        expectedResult: payload.expectedResult || '',
        kpi: payload.kpi || '',
        status: 'draft',
        aiFlags: [],
        unrealistic: false,
        entrepreneurId: 'u-local',
        painId: partial.painId,
      }
      this.items.unshift(task)
      this.draftId = id
      this.usingApi = false
      return task
    },
    async updateTask(id: string, partial: Partial<Task>) {
      const idx = this.items.findIndex((t) => t.id === id)
      if (idx < 0) return null

      const { api, getTokens } = useApi()
      if (this.usingApi && getTokens().accessToken) {
        const write: TaskWrite = {
          title: partial.title,
          industry: partial.industry,
          pain: partial.pain,
          constraints: partial.constraints,
          expectedResult: partial.expectedResult,
          kpi: partial.kpi,
        }
        const cleaned = Object.fromEntries(
          Object.entries(write).filter(([, v]) => v !== undefined),
        )
        if (Object.keys(cleaned).length) {
          try {
            const task = await api<Task>(`/tasks/${id}`, { method: 'PATCH', body: cleaned })
            this.items[idx] = task
            return task
          } catch {
            /* local merge below */
          }
        }
      }

      this.items[idx] = { ...this.items[idx], ...partial }
      return this.items[idx]
    },
    async runAiReview(id: string) {
      const task = this.byId(id)
      if (!task) return null

      const { api, getTokens } = useApi()
      if (this.usingApi && getTokens().accessToken) {
        try {
          const review = await api<AiTaskReview>(`/tasks/${id}/ai-review`, { method: 'POST' })
          return this.updateTaskLocal(id, {
            aiFlags: review.aiFlags,
            unrealistic: review.unrealistic,
          })
        } catch (e) {
          if (!(e instanceof ApiError)) throw e
        }
      }

      const review = reviewTz(task)
      return this.updateTaskLocal(id, {
        aiFlags: review.aiFlags,
        unrealistic: review.unrealistic,
      })
    },
    updateTaskLocal(id: string, partial: Partial<Task>) {
      const idx = this.items.findIndex((t) => t.id === id)
      if (idx < 0) return null
      this.items[idx] = { ...this.items[idx], ...partial }
      return this.items[idx]
    },
    async publish(id: string, force = false) {
      const { api, getTokens } = useApi()
      if (this.usingApi && getTokens().accessToken) {
        try {
          const task = await api<Task>(`/tasks/${id}/publish`, {
            method: 'POST',
            query: { force },
          })
          this.updateTaskLocal(id, task)
          return { ok: true as const, task }
        } catch (e) {
          if (e instanceof ApiError && e.status === 400) {
            const task = this.byId(id)
            return { ok: false as const, reason: 'unrealistic' as const, task: task! }
          }
        }
      }

      const reviewed = await this.runAiReview(id)
      if (!reviewed) return { ok: false as const, reason: 'not_found' as const }
      if (reviewed.unrealistic && !force) {
        return { ok: false as const, reason: 'unrealistic' as const, task: reviewed }
      }
      const painId =
        reviewed.painId ||
        `pain-${(reviewed.pain || reviewed.title || id).toLowerCase().replace(/\s+/g, '-').slice(0, 40)}`
      this.updateTaskLocal(id, { status: 'published' as TaskStatus, painId })
      this.updateTaskLocal(id, { status: 'matching' })
      return { ok: true as const, task: this.byId(id)! }
    },
    fromUpload(fileName: string) {
      return this.createDraft({
        title: `ТЗ из файла: ${fileName}`,
        pain: 'загружено из файла — уточните на roadmap',
        industry: '',
      })
    },
  },
})
