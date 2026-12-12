import type { Developer } from '~/types/models'

/** [Dev] Phase 1B. Names match the Figma frames. */
export const mockDevelopers: Developer[] = [
  {
    id: 'dev-1',
    name: 'Максим Ветров',
    company: 'Студия внедрения',
    categories: [],
    proofIds: ['proof-1', 'proof-2', 'proof-3'],
    activeKeyIds: ['key-claims'],
  },
  {
    id: 'dev-2',
    name: 'Анна Котова',
    company: 'Northline',
    categories: [],
    proofIds: ['proof-anna'],
    activeKeyIds: [],
  },
  {
    id: 'dev-3',
    name: 'Илья Орлов',
    categories: [],
    proofIds: [],
    activeKeyIds: ['key-churn'],
  },
]
