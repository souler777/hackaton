import { defineStore } from 'pinia'
import type {
  CodeReview,
  DeveloperProfile,
  DigestItem,
  ExpertiseCategory,
  OrderCard,
  Proof,
} from '~/types/models'

/** Developer cabinet: profile, proofs, expertise, code reviews, orders feed, digest. */
export const useDeveloperStore = defineStore('developer', {
  state: () => ({
    me: null as DeveloperProfile | null,
    proofs: [] as Proof[],
    categories: [] as ExpertiseCategory[],
    reviews: [] as CodeReview[],
    orders: [] as OrderCard[],
    ordersLoaded: false,
    digest: [] as DigestItem[],
    /** public profiles of other developers, by id */
    profiles: {} as Record<string, DeveloperProfile>,
  }),
  getters: {
    meId: (s) => s.me?.id || '',
    avgScore: (s) =>
      s.categories.length ? Math.round(s.categories.reduce((a, c) => a + c.score, 0) / s.categories.length) : 0,
    lastReview: (s) => s.reviews[0] || null,
    pendingSwaps: (s) => s.digest.filter((d) => d.type === 'role_swap_pending' && d.refId),
  },
  actions: {
    async fetchMe() {
      this.me = await api<DeveloperProfile>('/developers/me')
      this.categories = this.me.categories
      this.profiles[this.me.id] = this.me
      return this.me
    },
    async ensureMe() {
      return this.me || this.fetchMe()
    },
    async patchMe(body: { name?: string; company?: string | null }) {
      this.me = await api<DeveloperProfile>('/developers/me', { method: 'PATCH', body })
      return this.me
    },
    async fetchProofs() {
      this.proofs = await api<Proof[]>('/developers/me/proofs')
      return this.proofs
    },
    async addProof(body: { kind: Proof['kind']; title: string; url?: string; note?: string }) {
      const proof = await api<Proof>('/developers/me/proofs', { method: 'POST', body })
      this.proofs.unshift(proof)
      return proof
    },
    async removeProof(id: string) {
      await api(`/developers/me/proofs/${id}`, { method: 'DELETE' })
      this.proofs = this.proofs.filter((p) => p.id !== id)
    },
    async fetchCategories() {
      this.categories = await api<ExpertiseCategory[]>('/developers/me/categories')
      return this.categories
    },
    async recompute() {
      this.categories = await api<ExpertiseCategory[]>('/developers/me/expertise/recompute', { method: 'POST' })
      return this.categories
    },
    async fetchReviews() {
      this.reviews = await api<CodeReview[]>('/developers/me/code-reviews')
      return this.reviews
    },
    async startGithubReview(githubUrl: string, proofId?: string) {
      const r = await api<CodeReview>('/code-reviews', {
        method: 'POST',
        body: { githubUrl, consent: true, proofId: proofId || null },
      })
      this.reviews.unshift(r)
      return r
    },
    async startUploadReview(file: File) {
      const form = new FormData()
      form.append('file', file)
      form.append('consent', 'true')
      const r = await api<CodeReview>('/code-reviews/upload', { method: 'POST', body: form })
      this.reviews.unshift(r)
      return r
    },
    async fetchReview(id: string) {
      const r = await api<CodeReview>(`/code-reviews/${id}`)
      const i = this.reviews.findIndex((x) => x.id === id)
      if (i >= 0) this.reviews[i] = r
      else this.reviews.unshift(r)
      return r
    },
    async fetchOrders() {
      this.orders = await api<OrderCard[]>('/orders')
      this.ordersLoaded = true
      return this.orders
    },
    async fetchDigest() {
      try {
        this.digest = (await api<{ items: DigestItem[] }>('/ai/digest', { method: 'POST' })).items
      } catch {
        this.digest = []
      }
      return this.digest
    },
    async profile(id: string, force = false) {
      if (!force && this.profiles[id]) return this.profiles[id]
      const p = await api<DeveloperProfile>(`/developers/${id}`, { auth: false })
      this.profiles[id] = p
      return p
    },
    publicReviews(id: string) {
      return api<CodeReview[]>(`/developers/${id}/code-reviews`, { auth: false })
    },
  },
})
