/** Shared domain types — Phase 0 stubs. Ownership: Customer writes Task; Dev writes Key/Developer. */

export type UserRole = 'entrepreneur' | 'developer'
export type WorkFormat = 'solo' | 'company'

export type TaskStatus =
  | 'draft'
  | 'published'
  | 'matching'
  | 'in_pilot'
  | 'done'
  | 'frozen'
  | 'expired'
export type PilotStatus = 'active' | 'awaiting_confirm' | 'confirmed' | 'failed'
export type OrderAccess = 'open' | 'exclusive-you' | 'locked-by-other'
export type ExpertiseLevel = 'expert' | 'partial' | 'weak'

export interface Task {
  id: string
  title: string
  industry: string
  pain: string
  constraints: string
  expectedResult: string
  kpi: string
  status: TaskStatus
  aiFlags: string[]
  unrealistic?: boolean
  entrepreneurId: string
  /** Stable pain id for key matching */
  painId?: string
}

export interface Pilot {
  id: string
  taskId: string
  developerId: string
  kpi: string
  status: PilotStatus
  mentorId?: string
}

export interface Key {
  id: string
  painId: string
  painLabel: string
  industry: string
  holderDeveloperId: string
  grantedAt: string
  expiresAt: string
  daysLeft: number
  confirmedEffect: string
  revoked?: boolean
}

export interface Proof {
  id: string
  developerId: string
  kind: 'project' | 'certificate' | 'repo'
  title: string
  url?: string
  note?: string
}

export interface ExpertiseCategory {
  id: string
  name: string
  score: number
  verdict: ExpertiseLevel
  evidenceIds: string[]
  aiRationale: string
}

export interface Developer {
  id: string
  name: string
  company?: string
  categories: ExpertiseCategory[]
  proofIds: string[]
  activeKeyIds: string[]
}

export interface OrderCard {
  id: string
  taskId: string
  title: string
  pain: string
  industry: string
  budget: string
  deadline: string
  matchPercent: number
  access: OrderAccess
  keyHolderId?: string
}
