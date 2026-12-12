import { defineStore } from 'pinia'
import type { Task, TaskStatus } from '~/types/models'
import { mockTasks } from '~/mocks/tasks'
import { reviewTz } from '~/mocks/ai'

function uid() {
  return `task-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`
}

/** [Customer] — entrepreneur tasks / TZ roadmap */
export const useTasksStore = defineStore('tasks', {
  state: () => ({
    items: [...mockTasks] as Task[],
    draftId: null as string | null,
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((t) => t.id === id),
    draft: (s) => s.items.find((t) => t.id === s.draftId) || null,
    forEntrepreneur: (s) => s.items,
  },
  actions: {
    createDraft(partial: Partial<Task> = {}) {
      const id = uid()
      const task: Task = {
        id,
        title: partial.title || '',
        industry: partial.industry || '',
        pain: partial.pain || '',
        constraints: partial.constraints || '',
        expectedResult: partial.expectedResult || '',
        kpi: partial.kpi || '',
        status: 'draft',
        aiFlags: [],
        unrealistic: false,
        entrepreneurId: 'u-ent-1',
        painId: partial.painId,
      }
      this.items.unshift(task)
      this.draftId = id
      return task
    },
    updateTask(id: string, partial: Partial<Task>) {
      const idx = this.items.findIndex((t) => t.id === id)
      if (idx < 0) return null
      this.items[idx] = { ...this.items[idx], ...partial }
      return this.items[idx]
    },
    runAiReview(id: string) {
      const task = this.byId(id)
      if (!task) return null
      const review = reviewTz(task)
      return this.updateTask(id, {
        aiFlags: review.aiFlags,
        unrealistic: review.unrealistic,
      })
    },
    publish(id: string, force = false) {
      const task = this.runAiReview(id)
      if (!task) return { ok: false as const, reason: 'not_found' }
      if (task.unrealistic && !force) {
        return { ok: false as const, reason: 'unrealistic' as const, task }
      }
      const painId =
        task.painId ||
        `pain-${(task.pain || task.title || id).toLowerCase().replace(/\s+/g, '-').slice(0, 40)}`
      this.updateTask(id, { status: 'published' as TaskStatus, painId })
      this.updateTask(id, { status: 'matching' })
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
