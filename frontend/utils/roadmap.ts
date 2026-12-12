/** ТЗ constructor steps (Figma: Проблема → Боли → Ограничения → KPI → Условия) and role-swap questions. */

export type RoadmapStep = 'problem' | 'pains' | 'constraints' | 'kpi' | 'conditions'

export type StepMeta = {
  key: RoadmapStep
  label: string
  question: string
  subtitle: string
  placeholder: string
  aiTitle: string
  aiBody: string
  tags: string[]
}

export const roadmapSteps: StepMeta[] = [
  {
    key: 'problem',
    label: 'Проблема',
    question: 'Какую задачу решаем?',
    subtitle: 'Название и отрасль — без технологий',
    placeholder: 'Авторазбор претензий клиентов в поддержке',
    aiTitle: 'Начните с сути',
    aiBody: 'Сформулируйте проблему одним предложением. Укажите отрасль и кто страдает от неё.',
    tags: ['Суть', 'Отрасль', 'Роль'],
  },
  {
    key: 'pains',
    label: 'Боли',
    question: 'Что болит прямо сейчас?',
    subtitle: 'Измеримая боль: время, деньги, ошибки',
    placeholder: 'Операторы тратят 4 часа в день на ручную сортировку жалоб',
    aiTitle: 'Сделайте боль измеримой',
    aiBody: 'Опишите эффект в цифрах. Избегайте формулировок вроде «хотим внедрить ИИ».',
    tags: ['Время', 'Деньги', 'Ошибки'],
  },
  {
    key: 'constraints',
    label: 'Ограничения',
    question: 'Что нельзя нарушить?',
    subtitle: 'Технологические и бизнес-ограничения',
    placeholder: 'Интеграция с Битрикс24, хранение данных в РФ, без остановки текущей CRM.',
    aiTitle: 'Границы решения',
    aiBody: 'Интеграции, данные, compliance и сроки. Чем точнее рамки — тем точнее подбор исполнителя.',
    tags: ['Интеграции', 'Данные', 'Compliance'],
  },
  {
    key: 'kpi',
    label: 'KPI',
    question: 'Как поймём, что пилот успешен?',
    subtitle: 'Число, порог и выборка для подтверждения',
    placeholder: 'accuracy ≥ 80% на 50 размеченных кейсах за 7 дней',
    aiTitle: 'KPI — ключ к ключу',
    aiBody: 'Без числового KPI нельзя подтвердить пилот и выдать ключ на боль. Добавьте порог и выборку.',
    tags: ['Порог', 'Выборка', 'Срок'],
  },
  {
    key: 'conditions',
    label: 'Условия',
    question: 'Какие условия пилота?',
    subtitle: 'Срок, бюджет, формат результата',
    placeholder: 'Пилот 2 недели, бюджет до 120 000 ₽, на выходе — рабочий прототип и отчёт',
    aiTitle: 'Зафиксируйте рамки',
    aiBody: 'Условия снижают риск для обеих сторон: срок, бюджет и артефакт на выходе.',
    tags: ['Срок', 'Бюджет', 'Артефакт'],
  },
]

/** Task field edited on each step */
export const stepField: Record<RoadmapStep, 'title' | 'pain' | 'constraints' | 'kpi' | 'expectedResult'> = {
  problem: 'title',
  pains: 'pain',
  constraints: 'constraints',
  kpi: 'kpi',
  conditions: 'expectedResult',
}

/** Role swap: each side answers from the other side's seat. Backend keeps only the answers. */
export const ROLE_SWAP_QUESTIONS = {
  entrepreneur_as_developer: [
    'Вы — исполнитель. Как вы проверите, что решение действительно закрывает боль? Назовите метрику и порог.',
    'Какие данные и доступы вам понадобятся с первого дня пилота?',
    'Что может сорвать пилот с технической стороны и как вы это заметите?',
  ],
  developer_as_entrepreneur: [
    'Вы — владелец бизнеса. Сколько вы теряете из-за этой боли сейчас — время, деньги, клиенты?',
    'По какому результату вы как владелец поймёте, что пилот удался?',
    'Чем вы готовы пожертвовать ради результата: сроком, бюджетом или охватом?',
  ],
} as const
