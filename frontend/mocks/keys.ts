import type { Key } from '~/types/models'

/** [Dev] Phase 1B */
export const mockKeys: Key[] = [
  {
    id: 'key-claims',
    painId: 'pain-claims',
    painLabel: 'Автоматизация обработки заявок',
    industry: 'сервис',
    holderDeveloperId: 'dev-1',
    grantedAt: '2026-12-06T09:00:00.000Z',
    expiresAt: '2027-01-05T09:00:00.000Z',
    daysLeft: 18,
    confirmedEffect: '−43% времени обработки',
  },
  {
    id: 'key-old',
    painId: 'pain-receipts',
    painLabel: 'Ручной разбор чеков',
    industry: 'ритейл',
    holderDeveloperId: 'dev-1',
    grantedAt: '2026-10-01T09:00:00.000Z',
    expiresAt: '2026-10-31T09:00:00.000Z',
    daysLeft: 0,
    confirmedEffect: 'Пилот не подтвердили',
    revoked: true,
  },
  {
    id: 'key-churn',
    painId: 'pain-churn',
    painLabel: 'Прогнозировать отток клиентов за 30 дней',
    industry: 'подписки',
    holderDeveloperId: 'dev-3',
    grantedAt: '2026-12-01T09:00:00.000Z',
    expiresAt: '2026-12-31T09:00:00.000Z',
    daysLeft: 19,
    confirmedEffect: 'Ранний сигнал оттока',
  },
]
