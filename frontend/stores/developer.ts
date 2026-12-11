import { defineStore } from 'pinia'
import type { Developer, Proof, ExpertiseCategory } from '~/types/models'
import { mockDevelopers } from '~/mocks/developers'
import { mockProofs } from '~/mocks/proofs'
import { mockExpertise } from '~/mocks/expertise'

/** [Dev] — profile, proofs, categories */
export const useDeveloperStore = defineStore('developer', {
  state: () => ({
    meId: 'dev-1' as string,
    developers: [...mockDevelopers] as Developer[],
    proofs: [...mockProofs] as Proof[],
    categories: [...mockExpertise] as ExpertiseCategory[],
  }),
  getters: {
    me: (s) => s.developers.find((d) => d.id === s.meId),
    byId: (s) => (id: string) => s.developers.find((d) => d.id === id),
  },
  actions: {
    // Phase 1B: addProof, refreshCategories
  },
})
