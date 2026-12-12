/** [Customer] matches for entrepreneur developer list */

export interface MatchMock {
  developerId: string
  name: string
  matchPercent: number
  categories: string[]
  rationale: string
  taskId: string
}

export const mockMatches: MatchMock[] = [
  {
    developerId: 'dev-1',
    name: 'Максим Ветров',
    matchPercent: 92,
    categories: ['NLP', 'ритейл', 'поддержка'],
    rationale: 'Закрывал похожие боли в ритейле, есть подтверждённые пилоты.',
    taskId: 'task-1',
  },
  {
    developerId: 'dev-2',
    name: 'Анна Котова',
    matchPercent: 78,
    categories: ['классификация', 'LLM'],
    rationale: 'Сильный стек, частичное совпадение по отрасли.',
    taskId: 'task-1',
  },
  {
    developerId: 'dev-3',
    name: 'Илья Орлов',
    matchPercent: 71,
    categories: ['прогнозирование', 'логистика'],
    rationale: 'Подходит под складской прогноз.',
    taskId: 'task-2',
  },
]
