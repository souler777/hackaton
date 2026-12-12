/** [Customer] AI hints for TZ roadmap — Figma: Проблема → Боли → Ограничения → KPI → Условия */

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
    tags: ['СУТЬ', 'ОТРАСЛЬ', 'РОЛЬ'],
  },
  {
    key: 'pains',
    label: 'Боли',
    question: 'Что болит прямо сейчас?',
    subtitle: 'Измеримая боль: время, деньги, ошибки',
    placeholder: 'Операторы тратят 4 часа в день на ручную сортировку жалоб',
    aiTitle: 'Сделайте боль измеримой',
    aiBody: 'Опишите эффект в цифрах. Избегайте формулировок вроде «хотим внедрить ИИ».',
    tags: ['ВРЕМЯ', 'ДЕНЬГИ', 'ОШИБКИ'],
  },
  {
    key: 'constraints',
    label: 'Ограничения',
    question: 'Что нельзя нарушить?',
    subtitle: 'Технологические и бизнес-ограничения',
    placeholder: 'Интеграция с Битрикс24, хранение данных в РФ, без остановки текущей CRM.',
    aiTitle: 'Хорошая формулировка',
    aiBody: 'Вы описали процесс и эффект. Я выделил ключевые сущности и проверю их на следующих шагах.',
    tags: ['ПРОЦЕСС', 'МЕТРИКА', 'ЭФФЕКТ'],
  },
  {
    key: 'kpi',
    label: 'KPI',
    question: 'Как поймём, что пилот успешен?',
    subtitle: 'Число, порог и выборка для подтверждения',
    placeholder: 'accuracy ≥ 80% на 50 размеченных кейсах за 7 дней',
    aiTitle: 'KPI = ключ к ключу',
    aiBody: 'Без числового KPI нельзя подтвердить пилот и выдать ключ на боль. Добавьте порог и выборку.',
    tags: ['ПОРОГ', 'ВЫБОРКА', 'СРОК'],
  },
  {
    key: 'conditions',
    label: 'Условия',
    question: 'Какие условия пилота?',
    subtitle: 'Срок, бюджет, формат результата',
    placeholder: 'Пилот 2 недели, бюджет до 120 тыс., на выходе — рабочий прототип + отчёт',
    aiTitle: 'Зафиксируйте рамки',
    aiBody: 'Условия снижают риск для обеих сторон: срок, бюджет и артефакт на выходе.',
    tags: ['СРОК', 'БЮДЖЕТ', 'АРТЕФАКТ'],
  },
]

export function reviewTz(input: {
  title: string
  pain: string
  constraints: string
  expectedResult: string
  kpi: string
}): { aiFlags: string[]; unrealistic: boolean; hints: string[] } {
  const aiFlags: string[] = []
  const hints: string[] = []

  if (!input.pain.trim()) {
    aiFlags.push('не описана боль')
    hints.push('Добавьте конкретную боль бизнеса.')
  }
  if (!input.kpi.trim()) {
    aiFlags.push('не задан KPI')
    hints.push('Без KPI нельзя подтвердить пилот и выдать ключ.')
  } else if (!/\d/.test(input.kpi)) {
    aiFlags.push('KPI без числа')
    hints.push('Сделайте KPI измеримым числом.')
  }
  if (!input.constraints.trim()) {
    aiFlags.push('нет ограничений')
    hints.push('Укажите интеграции, срок или compliance.')
  }
  if (!input.expectedResult.trim()) {
    aiFlags.push('нет условий пилота')
  }

  const unrealistic =
    aiFlags.includes('не задан KPI') ||
    (aiFlags.includes('не описана боль') && aiFlags.includes('нет ограничений'))

  if (unrealistic) {
    hints.push('Вердикт: ТЗ пока нереалистично для публикации.')
  }

  return { aiFlags, unrealistic, hints }
}
