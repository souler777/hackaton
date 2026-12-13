import { defineStore } from 'pinia'
import type { Chat, ChatMessage } from '~/types/models'

let timer: ReturnType<typeof setInterval> | null = null

/**
 * Chats between the entrepreneur and the developer (they replaced the role swap).
 * The list is polled while a cabinet is open; an open conversation polls its new messages with a cursor.
 */
export const useChatsStore = defineStore('chats', {
  state: () => ({
    items: [] as Chat[],
    loaded: false,
    messages: {} as Record<string, ChatMessage[]>,
  }),
  getters: {
    byId: (s) => (id: string) => s.items.find((c) => c.id === id),
    unread: (s) => s.items.reduce((n, c) => n + c.unreadCount, 0),
    forTask: (s) => (taskId: string) => s.items.filter((c) => c.taskId === taskId),
  },
  actions: {
    upsert(chat: Chat) {
      const i = this.items.findIndex((c) => c.id === chat.id)
      if (i >= 0) this.items[i] = chat
      else this.items.unshift(chat)
      return chat
    },
    async fetchAll() {
      try {
        this.items = await api<Chat[]>('/chats')
        this.loaded = true
      } catch {
        /* polling must never break the page */
      }
      return this.items
    },
    async fetchOne(id: string) {
      return this.upsert(await api<Chat>(`/chats/${id}`))
    },
    /** entrepreneur: taskId + developerId (from the matches); developer: taskId of an open order */
    async open(body: { taskId: string; developerId?: string } | { pilotId: string }) {
      return this.upsert(await api<Chat>('/chats', { method: 'POST', body }))
    },
    /** first load: the latest messages; then only the new ones after the last id */
    async loadMessages(id: string) {
      const have = this.messages[id] || []
      const last = have[have.length - 1]
      const fresh = await api<ChatMessage[]>(`/chats/${id}/messages`, {
        query: { ...(last ? { after: last.id } : { limit: 100 }), markRead: true },
      })
      if (fresh.length || !last) this.messages[id] = [...have, ...fresh]
      const chat = this.byId(id)
      if (chat) chat.unreadCount = 0
      return fresh
    },
    async send(id: string, text: string) {
      const msg = await api<ChatMessage>(`/chats/${id}/messages`, { method: 'POST', body: { text } })
      const list = this.messages[id] || []
      if (!list.some((m) => m.id === msg.id)) this.messages[id] = [...list, msg]
      const chat = this.byId(id)
      if (chat) chat.lastMessage = msg
      return msg
    },
    async sendFile(id: string, file: File, text = '') {
      const form = new FormData()
      form.append('file', file)
      form.append('text', text)
      const msg = await api<ChatMessage>(`/chats/${id}/files`, { method: 'POST', body: form })
      const list = this.messages[id] || []
      if (!list.some((m) => m.id === msg.id)) this.messages[id] = [...list, msg]
      const chat = this.byId(id)
      if (chat) chat.lastMessage = msg
      return msg
    },
    startPolling(ms = 20000) {
      this.fetchAll()
      if (timer) return
      timer = setInterval(() => {
        if (document.visibilityState === 'visible') this.fetchAll()
      }, ms)
    },
    stopPolling() {
      if (timer) clearInterval(timer)
      timer = null
    },
  },
})
