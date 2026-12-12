import type { ExpertiseCategory } from '~/types/models'

/** [Dev] Phase 1B — scores from the expertise frame. */
export const mockExpertise: ExpertiseCategory[] = [
  {
    id: 'cat-auto',
    name: 'Автоматизация бизнес-процессов',
    score: 94,
    verdict: 'expert',
    evidenceIds: ['proof-1'],
    aiRationale: 'Закрытый производственный кейс и повторяемый KPI.',
  },
  {
    id: 'cat-ai',
    name: 'AI-интеграция',
    score: 86,
    verdict: 'expert',
    evidenceIds: ['proof-3', 'proof-2'],
    aiRationale: 'Есть сертификат и репозиторий с прикладной моделью.',
  },
  {
    id: 'cat-web',
    name: 'Веб-разработка',
    score: 62,
    verdict: 'partial',
    evidenceIds: ['proof-2'],
    aiRationale: 'Интерфейсы есть, отдельных продуктовых запусков мало.',
  },
  {
    id: 'cat-data',
    name: 'Аналитика данных',
    score: 38,
    verdict: 'weak',
    evidenceIds: [],
    aiRationale: 'В доказательствах нет самостоятельного аналитического кейса.',
  },
]
