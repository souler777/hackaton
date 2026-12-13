/** ТЗ constructor: three steps in plain words — problem, limits, result and price. */

export type RoadmapStep = 'problem' | 'constraints' | 'result'
export type TaskField = 'title' | 'industry' | 'pain' | 'constraints' | 'kpi' | 'expectedResult'

export type StepMeta = {
  key: RoadmapStep
  label: string
  question: string
  subtitle: string
  aiTitle: string
  aiBody: string
  /** task fields edited on this step (sent to the AI to keep suggestions on topic) */
  fields: TaskField[]
}

export const roadmapSteps: StepMeta[] = [
  {
    key: 'problem',
    label: 'Проблема',
    question: 'Что нужно решить?',
    subtitle: 'Название, отрасль и чем проблема мешает бизнесу сейчас',
    aiTitle: 'Начните с сути',
    aiBody: 'Опишите проблему своими словами: что происходит, кто страдает и сколько это стоит. Технологии называть не нужно.',
    fields: ['title', 'industry', 'pain'],
  },
  {
    key: 'constraints',
    label: 'Ограничения',
    question: 'Что важно учесть?',
    subtitle: 'Ваши системы, данные и правила, которые нельзя нарушить',
    aiTitle: 'Границы решения',
    aiBody: 'С какими программами нужно работать, где хранятся данные, что нельзя останавливать. Так исполнитель не предложит лишнего.',
    fields: ['constraints'],
  },
  {
    key: 'result',
    label: 'Результат и цена',
    question: 'Как поймём, что задача решена?',
    subtitle: 'Измеримый результат, срок и сколько вы готовы заплатить',
    aiTitle: 'Результат в цифрах',
    aiBody: 'Цифра, по которой вы примете работу, срок и бюджет. По этой цифре исполнитель получит подтверждение опыта.',
    fields: ['kpi', 'expectedResult'],
  },
]

export const FIELD_LABEL: Record<TaskField, string> = {
  title: 'Название',
  industry: 'Отрасль',
  pain: 'Проблема',
  constraints: 'Ограничения',
  kpi: 'Результат',
  expectedResult: 'Срок и формат',
}

/** quick picks for the «Ограничения» step */
export const CONSTRAINT_PICKS = [
  'Данные не покидают РФ',
  'Работаем на своей инфраструктуре, без внешних сервисов',
  'Текущие системы работают без остановки',
  'Есть персональные данные (152-ФЗ)',
  'Интеграция с 1С',
  'Интеграция с Битрикс24 или amoCRM',
  'Выгрузка данных за последние 3 месяца',
]

export const PAIN_UNITS = ['часов в неделю', 'часов в день', '₽ в месяц', '% заказов с ошибками', 'клиентов в месяц теряем']
export const RESULT_UNITS = ['%', 'минут', 'часов', '₽', 'штук']
export const DEADLINE_UNITS = ['недели', 'дней', 'месяца']
export const DELIVERABLES = [
  'работающее решение и отчёт о результате',
  'прототип, который можно проверить на своих данных',
  'интеграция в наши системы',
  'отчёт с рекомендациями',
]

export type Tone = 'empty' | 'weak' | 'ok' | 'good'

/** How clear the current step is — drives the colour of the AI panel. Mirrors the server scoring. */
export function stepTone(key: RoadmapStep, f: { title: string; industry: string; pain: string; constraints: string; kpi: string; expectedResult: string; budget: number | null }): Tone {
  const num = (s: string) => /\d/.test(s)
  if (key === 'problem') {
    if (!f.title.trim() && !f.pain.trim()) return 'empty'
    if (f.title.trim().length < 6 || f.pain.trim().length < 25) return 'weak'
    return measured(f.pain) && f.industry.trim() ? 'good' : 'ok'
  }
  if (key === 'constraints') {
    const c = f.constraints.trim()
    if (!c) return 'empty'
    if (c.length < 15) return 'weak'
    return c.length >= 40 ? 'good' : 'ok'
  }
  if (!f.kpi.trim() && !f.expectedResult.trim() && !f.budget) return 'empty'
  const hits = [num(f.kpi), /\d+\s*(дн|день|недел|нед|месяц|мес)/i.test(f.expectedResult), !!f.budget].filter(Boolean).length
  return hits === 3 ? 'good' : hits === 2 ? 'ok' : 'weak'
}

export const TONE_TEXT: Record<Tone, { title: string; body: string }> = {
  empty: { title: '', body: '' },
  weak: { title: 'Пока размыто', body: 'Исполнителю будет трудно оценить задачу. Добавьте конкретику — подсказка ниже.' },
  ok: { title: 'Уже понятно', body: 'Основное ясно. Одна-две цифры сделают задачу точнее.' },
  good: { title: 'Хорошая формулировка', body: 'Всё конкретно и измеримо — можно идти дальше.' },
}

/** a number with a unit (hours, money, percent, pieces…) — «1С» or «Excel 2016» do not count */
export function measured(text: string) {
  return /\d[\d\s.,]*\s*(час|ч\b|мин|дн|день|недел|месяц|₽|руб|тыс|млн|%|процент|раз|заказ|шт|штук|клиент|человек|сотрудник|ошиб|заявк)/i.test(text)
}
