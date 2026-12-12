import { defineStore } from 'pinia'
import type { Developer, ExpertiseCategory, Proof } from '~/types/models'
import { mockDevelopers } from '~/mocks/developers'
import { mockExpertise } from '~/mocks/expertise'
import { mockProofs } from '~/mocks/proofs'

export interface DevNotice {
  id: string
  text: string
  read: boolean
}

function verdictFor(score: number): ExpertiseCategory['verdict'] {
  if (score >= 85) return 'expert'
  if (score >= 60) return 'partial'
  return 'weak'
}

/** [Dev] — profile, proofs, categories, notifications */
export const useDeveloperStore = defineStore('developer', {
  state: () => ({
    meId: 'dev-1' as string,
    developers: mockDevelopers.map((d) => ({ ...d, categories: d.id === 'dev-1' ? mockExpertise.map((c) => ({ ...c })) : d.categories })) as Developer[],
    proofs: mockProofs.map((p) => ({ ...p })) as Proof[],
    categories: mockExpertise.map((c) => ({ ...c })) as ExpertiseCategory[],
    notices: [
      { id: 'n1', text: 'Совпадение 94% — сократить простой оборудования на 20%.', read: false },
      { id: 'n2', text: 'Ключ на «Автоматизация обработки заявок» активен ещё 18 дней.', read: false },
      { id: 'n3', text: 'Пилот по простоям линии ждёт, пока заказчик подтвердит KPI.', read: true },
    ] as DevNotice[],
  }),
  getters: {
    me: (s) => s.developers.find((d) => d.id === s.meId),
    byId: (s) => (id: string) => s.developers.find((d) => d.id === id),
    myProofs: (s) => s.proofs.filter((p) => p.developerId === s.meId),
    proofsFor: (s) => (developerId: string) => s.proofs.filter((p) => p.developerId === developerId),
    unread: (s) => s.notices.filter((n) => !n.read).length,
  },
  actions: {
    addProof(input: { kind: Proof['kind']; title: string; url?: string; note?: string }) {
      const id = `proof-${Date.now()}`
      this.proofs.unshift({ id, developerId: this.meId, ...input })
      const me = this.developers.find((d) => d.id === this.meId)
      me?.proofIds.unshift(id)
    },
    removeProof(id: string) {
      this.proofs = this.proofs.filter((p) => p.id !== id)
      const me = this.developers.find((d) => d.id === this.meId)
      if (me) me.proofIds = me.proofIds.filter((pid) => pid !== id)
      this.categories.forEach((c) => {
        c.evidenceIds = c.evidenceIds.filter((eid) => eid !== id)
      })
    },
    addCategory(name: string) {
      const trimmed = name.trim()
      if (!trimmed) return
      this.categories.push({
        id: `cat-${Date.now()}`,
        name: trimmed,
        score: 20,
        verdict: 'weak',
        evidenceIds: [],
        aiRationale: 'Категория добавлена вручную, доказательств пока нет.',
      })
    },
    refreshCategories() {
      this.categories = this.categories.map((c) => {
        const score = Math.max(0, Math.min(100, c.score + (c.evidenceIds.length ? 2 : -3)))
        return {
          ...c,
          score,
          verdict: verdictFor(score),
          aiRationale: c.evidenceIds.length
            ? 'Пересчёт учёл приложенные доказательства.'
            : 'Без доказательств оценка снижена.',
        }
      })
    },
    markNotice(id: string) {
      const notice = this.notices.find((n) => n.id === id)
      if (notice) notice.read = true
    },
    markAllNotices() {
      this.notices.forEach((n) => {
        n.read = true
      })
    },
  },
})
