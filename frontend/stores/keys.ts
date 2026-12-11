import { defineStore } from 'pinia'
import type { Key, Pilot } from '~/types/models'
import { mockKeys } from '~/mocks/keys'
import { mockPilots } from '~/mocks/pilots'

/**
 * [Dev] owns this store.
 * [Customer] may call grantFromPilot after KPI confirm (shared Pilot+Key contract).
 */
export const useKeysStore = defineStore('keys', {
  state: () => ({
    keys: [...mockKeys] as Key[],
    pilots: [...mockPilots] as Pilot[],
  }),
  getters: {
    activeFor: (s) => (developerId: string) =>
      s.keys.filter((k) => k.holderDeveloperId === developerId && !k.revoked && k.daysLeft > 0),
    byPain: (s) => (painId: string) =>
      s.keys.find((k) => k.painId === painId && !k.revoked && k.daysLeft > 0),
  },
  actions: {
    /** Called when entrepreneur confirms pilot KPI → grants 30-day key on that pain. */
    grantFromPilot(_pilotId: string) {
      // Phase 1B / demo glue
    },
    revoke(keyId: string) {
      const key = this.keys.find((k) => k.id === keyId)
      if (key) key.revoked = true
    },
  },
})
