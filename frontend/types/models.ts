/** Domain types — 1:1 with the backend OpenAPI schemas (GET /openapi.json). */

export type UserRole = 'entrepreneur' | 'developer'
export type WorkFormat = 'solo' | 'company'

export interface User {
  id: string
  email: string
  role: UserRole | null
  workFormat: WorkFormat | null
  companyVerified: boolean
  displayName: string
}

export interface AuthResponse {
  accessToken: string
  refreshToken: string
  user: User
}

export interface MagicLinkSent {
  sent: boolean
  expiresInMinutes: number
  devLink?: string | null
}

export type TaskStatus = 'draft' | 'published' | 'matching' | 'in_pilot' | 'done' | 'frozen' | 'expired'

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
  painId?: string | null
  publishedAt?: string | null
  expiresAt?: string | null
  editCount?: number
  frozen?: boolean
  frozenReason?: string | null
}

export type TaskWrite = Partial<Pick<Task, 'title' | 'industry' | 'pain' | 'constraints' | 'expectedResult' | 'kpi'>>

export interface AiTaskReview {
  aiFlags: string[]
  unrealistic: boolean
  hints: string[]
  qualityScore?: number | null
}

export type PilotStatus = 'active' | 'awaiting_confirm' | 'confirmed' | 'failed'

export interface Pilot {
  id: string
  taskId: string
  developerId: string
  kpi: string
  status: PilotStatus
  mentorId?: string | null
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
  lastOrderTouchAt?: string | null
}

export interface Proof {
  id: string
  developerId: string
  kind: 'project' | 'certificate' | 'repo'
  title: string
  url?: string | null
  note?: string | null
}

export type ExpertiseLevel = 'expert' | 'partial' | 'weak'

export interface ExpertiseCategory {
  id: string
  name: string
  score: number
  verdict: ExpertiseLevel
  evidenceIds: string[]
  aiRationale: string
}

export interface DeveloperProfile {
  id: string
  userId: string
  name: string
  company?: string | null
  categories: ExpertiseCategory[]
  proofIds: string[]
  activeKeyIds: string[]
}

export type OrderAccess = 'open' | 'exclusive-you' | 'locked-by-other'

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
  keyHolderId?: string | null
}

export interface MatchItem {
  developerId: string
  matchPercent: number
  rationale: string
  categories?: string[]
}

export type RoleSwapStatus = 'pending' | 'passed' | 'failed'
export type RoleSwapSide = 'entrepreneur_as_developer' | 'developer_as_entrepreneur'

export interface RoleSwap {
  id: string
  taskId: string
  developerId: string
  entrepreneurId: string
  status: RoleSwapStatus
  entrepreneurAnswers?: string[] | null
  developerAnswers?: string[] | null
}

export interface AppNotification {
  id: string
  type: string
  text: string
  read: boolean
  createdAt: string
}

export interface DigestItem {
  type: string
  text: string
  refId?: string | null
}

export type CodeReviewStatus = 'queued' | 'fetching' | 'analyzing' | 'reviewing' | 'done' | 'failed'

export interface CodeReviewFinding {
  severity: 'critical' | 'major' | 'minor'
  category: string
  title: string
  file?: string
  line?: number
}

export interface CodeReviewReport {
  passport?: {
    name?: string
    url?: string | null
    languages?: { name: string; share?: number; lines?: number }[]
    frameworks?: string[]
    linesOfCode?: number
    files?: number
  }
  summary?: {
    purpose?: string
    overview?: string
    architecture?: string
    businessSummary?: string
  }
  scores?: {
    overall: number
    level: string
    confidence: string
    dimensions: { key: string; title: string; weight: number; score: number }[]
  }
  strengths?: { text: string }[]
  findings?: (CodeReviewFinding & { why?: string; fix?: string })[]
  productionReadiness?: { item: string; ok: boolean }[]
  techDebtHours?: number
  recommendations?: unknown[]
  authenticity?: { flags?: string[] }
  [key: string]: unknown
}

export interface CodeReview {
  id: string
  developerId: string
  proofId?: string | null
  source: 'github' | 'upload'
  repoUrl?: string | null
  name: string
  commit?: string | null
  status: CodeReviewStatus
  stage: string
  progress: number
  errorCode?: string | null
  error?: string | null
  overallScore?: number | null
  level?: 'junior' | 'middle' | 'senior' | null
  report?: CodeReviewReport | null
  createdAt: string
  finishedAt?: string | null
}

export interface DemoReviewResponse {
  coveragePercent: number
  strengths: string[]
  gaps: string[]
  summary: string
}

export interface PilotWeeklyResponse {
  summary: string
  askNext: string[]
}

export interface TaskRewriteSuggestion {
  field: string
  suggestion: string
  reason: string
}

export interface SimilarPilot {
  pilotId: string
  taskTitle: string
  industry: string
  kpi: string
  similarity: number
}
