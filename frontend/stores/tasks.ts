import { defineStore } from 'pinia'
import type { Task } from '~/types/models'
import { mockTasks } from '~/mocks/tasks'

/** [Customer] — entrepreneur tasks / TZ roadmap */
export const useTasksStore = defineStore('tasks', {
  state: () => ({
    items: [...mockTasks] as Task[],
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((t) => t.id === id),
  },
  actions: {
    // Phase 1A: create / update / publish
  },
})
