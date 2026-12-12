import type { Proof } from '~/types/models'

/** [Dev] Phase 1B */
export const mockProofs: Proof[] = [
  {
    id: 'proof-1',
    developerId: 'dev-1',
    kind: 'project',
    title: 'Снижение простоя линии на 20%',
    note: 'Пилот на производстве, классификатор остановок',
  },
  {
    id: 'proof-2',
    developerId: 'dev-1',
    kind: 'repo',
    title: 'github.com/maxim/line-kpi',
    url: 'https://github.com/souler777/hackaton',
    note: 'Репозиторий с разметкой простоев',
  },
  {
    id: 'proof-3',
    developerId: 'dev-1',
    kind: 'certificate',
    title: 'Сертификат по интеграции LLM',
    note: 'Практикум, 2025',
  },
  {
    id: 'proof-anna',
    developerId: 'dev-2',
    kind: 'project',
    title: 'Прогноз оттока для подписки',
    note: 'Удержание за 30 дней',
  },
]
