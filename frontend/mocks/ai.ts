/** [Customer] AI hints for TZ roadmap */

export type RoadmapStep = 'problem' | 'pains' | 'constraints' | 'result' | 'kpi'

export const aiHintsByStep: Record<RoadmapStep, string[]> = {
  problem: [
    'Сформулируйте проблему одним предложением без технологий.',
    'Укажите отрасль и кто страдает от проблемы (отдел/роль).',
  ],
  pains: [
    'Опишите измеримую боль: время, деньги, ошибки.',
    'Избегайте общих формулировок вроде «хотим ИИ».',
  ],
  constraints: [
    'Срок, бюджет, доступы к данным, интеграции.',
    'Что точно нельзя трогать в пилоте?',
  ],
  result: [
    'Какой артефакт получите на выходе пилота?',
    'Демо, отчёт, прототип API — выберите одно главное.',
  ],
  kpi: [
    'KPI должен быть числом с порогом и выборкой.',
    'Пример: accuracy ≥ 80% на 50 кейсах за 7 дней.',
  ],
}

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
    hints.push('Укажите срок или бюджет — иначе оценка нереалистична.')
  }
  if (!input.expectedResult.trim()) {
    aiFlags.push('нет ожидаемого результата')
  }

  const unrealistic =
    aiFlags.includes('не задан KPI') ||
    (aiFlags.includes('не описана боль') && aiFlags.includes('нет ограничений'))

  if (unrealistic) {
    hints.push('Вердикт: ТЗ пока нереалистично для публикации.')
  }

  return { aiFlags, unrealistic, hints }
}
