import type { Pilot } from '~/types/models'

/** Shared Pilot contract — Customer confirm KPI → Keys.grantFromPilot */
export const mockPilots: Pilot[] = [
  {
    id: 'pilot-1',
    taskId: 'task-2',
    developerId: 'dev-3',
    kpi: 'MAPE ≤ 15% на тестовой выборке 30 дней',
    status: 'awaiting_confirm',
  },
  {
    id: 'pilot-2',
    taskId: 'task-1',
    developerId: 'dev-1',
    kpi: 'accuracy ≥ 80% на 50 размеченных кейсах',
    status: 'active',
  },
]
