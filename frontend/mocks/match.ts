/** [Customer] matches for entrepreneur developer list */

export interface MatchMock {
  developerId: string
  name: string
  specialty: string
  matchPercent: number
  categories: string[]
  rationale: string
  taskId: string
  projects: number
  keysLabel: string
  keyFree?: boolean
}

export const mockMatches: MatchMock[] = [
  {
    developerId: 'dev-1',
    name: 'Максим Ветров',
    specialty: 'AI / DATA',
    matchPercent: 94,
    categories: ['AI-интеграции', 'NLP'],
    rationale: 'Закрывал похожие боли в ритейле, есть подтверждённые пилоты.',
    taskId: 'task-1',
    projects: 3,
    keysLabel: '2 активных ключа',
  },
  {
    developerId: 'dev-2',
    name: 'Анна Соколова',
    specialty: 'AUTOMATION / LOW-CODE',
    matchPercent: 89,
    categories: ['автоматизация', 'LLM'],
    rationale: 'Сильный стек, частичное совпадение по отрасли.',
    taskId: 'task-1',
    projects: 4,
    keysLabel: '1 активный ключ',
  },
  {
    developerId: 'dev-3',
    name: 'Роман Ильин',
    specialty: 'BACKEND / INTEGRATION',
    matchPercent: 84,
    categories: ['интеграции', 'CRM'],
    rationale: 'Подходит под интеграции и контур данных.',
    taskId: 'task-1',
    projects: 5,
    keysLabel: 'ключ свободен',
    keyFree: true,
  },
  {
    developerId: 'dev-3',
    name: 'Роман Ильин',
    specialty: 'BACKEND / INTEGRATION',
    matchPercent: 71,
    categories: ['прогнозирование', 'логистика'],
    rationale: 'Подходит под складской прогноз.',
    taskId: 'task-2',
    projects: 5,
    keysLabel: 'ключ свободен',
    keyFree: true,
  },
]
