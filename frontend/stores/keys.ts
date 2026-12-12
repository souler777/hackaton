import { defineStore } from 'pinia'
import type { Key, OrderAccess, Pilot } from '~/types/models'
import { mockKeys } from '~/mocks/keys'
import { mockPilots } from '~/mocks/pilots'
import { mockTasks } from '~/mocks/tasks'

/**
 * [Dev] owns this store.
 * [Customer] calls grantFromPilot after KPI confirm.
 * Grant stays compatible with the Phase 1A pilots.
 */
export const useKeysStore = defineStore('keys', {
  state: () => ({
    keys: mockKeys.map((k) => ({ ...k })) as Key[],
    pilots: mockPilots.map((p) => ({ ...p })) as Pilot[],
  }),
  getters: {
    activeFor: (s) => (developerId: string) =>
      s.keys.filter((k) => k.holderDeveloperId === developerId && !k.revoked && k.daysLeft > 0),
    historyFor: (s) => (developerId: string) =>
      s.keys.filter((k) => k.holderDeveloperId === developerId && (k.revoked || k.daysLeft <= 0)),
    byPain: (s) => (painId: string) =>
      s.keys.find((k) => k.painId === painId && !k.revoked && k.daysLeft > 0),
    forDeveloper: (s) => (developerId: string) =>
      s.pilots.filter((p) => p.developerId === developerId),
    accessFor: (s) => (painId: string, developerId: string): OrderAccess => {
      const key = s.keys.find((k) => k.painId === painId && !k.revoked && k.daysLeft > 0)
      if (!key) return 'open'
      return key.holderDeveloperId === developerId ? 'exclusive-you' : 'locked-by-other'
    },
  },
  actions: {
    /** Called when entrepreneur confirms pilot KPI → grants 30-day key on that pain. */
    grantFromPilot(pilotId: string) {
      const pilot = this.pilots.find((p) => p.id === pilotId)
      if (!pilot) return null

      pilot.status = 'confirmed'
      const task = mockTasks.find((t) => t.id === pilot.taskId)
      const painId = task?.painId || `pain-${pilot.taskId}`
      const painLabel = task?.pain || task?.title || 'боль'
      const industry = task?.industry || 'general'

      const existing = this.keys.find((k) => k.painId === painId && !k.revoked)
      if (existing) existing.revoked = true

      const now = new Date()
      const expires = new Date(now.getTime() + 30 * 24 * 60 * 60 * 1000)
      const key: Key = {
        id: `key-${Date.now().toString(36)}`,
        painId,
        painLabel,
        industry,
        holderDeveloperId: pilot.developerId,
        grantedAt: now.toISOString(),
        expiresAt: expires.toISOString(),
        daysLeft: 30,
        confirmedEffect: pilot.kpi || 'KPI confirmed',
        revoked: false,
      }
      this.keys.unshift(key)
      return { pilot, key }
    },
    submitPilot(pilotId: string) {
      const pilot = this.pilots.find((p) => p.id === pilotId)
      if (pilot && pilot.status === 'active') pilot.status = 'awaiting_confirm'
    },
    revoke(keyId: string) {
      const key = this.keys.find((k) => k.id === keyId)
      if (key) {
        key.revoked = true
        key.daysLeft = 0
      }
    },
  },
})
