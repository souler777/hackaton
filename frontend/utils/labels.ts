import type { ExpertiseLevel, OrderAccess, PilotStatus, TaskStatus } from '~/types/models'

export const TASK_STATUS: Record<TaskStatus, string> = {
  draft: 'Черновик',
  published: 'Опубликована',
  matching: 'Ищем исполнителя',
  in_pilot: 'В работе',
  done: 'Решена',
  frozen: 'Заморожена',
  expired: 'Истёк срок',
}

export const PILOT_STATUS: Record<PilotStatus, string> = {
  active: 'В работе',
  awaiting_confirm: 'Ждёт проверки',
  confirmed: 'Принято',
  failed: 'Не принято',
}

export const ORDER_ACCESS: Record<OrderAccess, string> = {
  open: 'Открыт',
  'exclusive-you': 'Ваш ключ',
  'locked-by-other': 'У другого исполнителя',
}

export const VERDICT: Record<ExpertiseLevel, string> = {
  expert: 'Эксперт',
  partial: 'Уверенно',
  weak: 'Начальный',
}

export const LEVEL: Record<string, string> = {
  junior: 'Начальный уровень',
  middle: 'Средний уровень',
  senior: 'Сильный уровень',
}

export const PROOF_KIND: Record<string, string> = {
  project: 'Проект',
  certificate: 'Сертификат',
  repo: 'Репозиторий',
}

/** Russian plural: plural(5, ['день', 'дня', 'дней']) */
export function plural(n: number, forms: [string, string, string]) {
  const a = Math.abs(n) % 100
  const b = a % 10
  if (a > 10 && a < 20) return forms[2]
  if (b > 1 && b < 5) return forms[1]
  if (b === 1) return forms[0]
  return forms[2]
}

export function shortDate(iso?: string | null) {
  if (!iso) return '—'
  const d = new Date(iso)
  return d.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: '2-digit' })
}

export function timeAgo(iso?: string | null) {
  if (!iso) return ''
  const diff = Date.now() - new Date(iso).getTime()
  const min = Math.round(diff / 60000)
  if (min < 1) return 'только что'
  if (min < 60) return `${min} мин назад`
  const h = Math.round(min / 60)
  if (h < 24) return `${h} ${plural(h, ['час', 'часа', 'часов'])} назад`
  const d = Math.round(h / 24)
  return `${d} ${plural(d, ['день', 'дня', 'дней'])} назад`
}

export function daysUntil(iso?: string | null) {
  if (!iso) return null
  return Math.max(0, Math.ceil((new Date(iso).getTime() - Date.now()) / 86400000))
}

const LEGAL = /^(ооо|оао|зао|пао|ао|ип|нко|ano|llc|ltd|inc)$/i

/** «ООО «Северная линия»» → «Северная линия» (for initials and greetings) */
export function personName(name?: string | null) {
  const words = (name || '').replace(/[«»"'“”]/g, ' ').trim().split(/\s+/).filter(Boolean)
  return (words.length > 1 && LEGAL.test(words[0]) ? words.slice(1) : words).join(' ')
}

export function isCompanyName(name?: string | null) {
  return LEGAL.test((name || '').trim().split(/\s+/)[0] || '')
}

export function initialsOf(name?: string | null) {
  const parts = (personName(name) || '?').split(/\s+/).filter(Boolean)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return (parts[0] || '?').slice(0, 2).toUpperCase()
}

export function greeting() {
  const h = new Date().getHours()
  if (h < 6) return 'Доброй ночи'
  if (h < 12) return 'Доброе утро'
  if (h < 18) return 'Добрый день'
  return 'Добрый вечер'
}
