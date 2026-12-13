import type { FetchOptions } from 'ofetch'

/** Error from the backend: `{ detail, code }` (see backend/app/core/errors.py). */
export class ApiError extends Error {
  status: number
  code: string
  detail: unknown

  constructor(status: number, code: string, message: string, detail?: unknown) {
    super(message)
    this.status = status
    this.code = code
    this.detail = detail
  }
}

/** Human texts for codes where the server detail is technical or missing. */
const CODE_TEXT: Record<string, string> = {
  network: 'Нет связи с сервером. Проверьте интернет и попробуйте ещё раз.',
  invalid_credentials: 'Неверный email или пароль.',
  email_taken: 'Этот email уже зарегистрирован — войдите.',
  invalid_token: 'Сессия истекла — войдите снова.',
  not_authenticated: 'Нужно войти в аккаунт.',
  role_locked: 'Роль уже выбрана, сменить её нельзя.',
  role_required: 'Это действие недоступно для вашей роли.',
  task_unrealistic: 'AI считает, что задаче не хватает деталей — допишите результат и проблему или опубликуйте с пометкой.',
  pain_locked: 'Ключ на эту боль у другого разработчика.',
  too_many_attempts: 'Слишком много неверных попыток входа. Подождите 15 минут.',
  review_duplicate: 'Этот проект уже проверен или стоит в очереди.',
  review_queue_full: 'В очереди уже много проектов — дождитесь, пока часть проверится.',
  task_not_open: 'Задача закрыта или ещё не опубликована.',
  code_review_disabled: 'Проверка кода временно отключена на сервере.',
  too_many_requests: 'Слишком много попыток — подождите немного.',
  validation_error: 'Проверьте заполнение полей.',
}

function messageFrom(status: number, body: any): { code: string; message: string; detail: unknown } {
  const code: string = body?.code || (status === 422 ? 'validation_error' : `http_${status}`)
  const detail = body?.detail
  let message = ''
  if (typeof detail === 'string' && detail !== code && /[а-яё]/i.test(detail)) message = detail
  else if (detail && typeof detail === 'object' && !Array.isArray(detail) && typeof detail.message === 'string') {
    message = detail.message
  }
  if (!message) message = CODE_TEXT[code] || (status >= 500 ? 'Сервер временно недоступен.' : 'Не удалось выполнить запрос.')
  return { code, message, detail }
}

export function errorText(e: unknown): string {
  if (e instanceof ApiError) return e.message
  if (e instanceof Error && e.message) return e.message
  return 'Что-то пошло не так.'
}

let refreshing: Promise<boolean> | null = null

type ApiOptions = Omit<FetchOptions<'json'>, 'body'> & { body?: any; auth?: boolean }

/**
 * Typed call to the Сплав API. Adds the bearer token, refreshes it once on 401,
 * and turns any failure into `ApiError` with a Russian message.
 */
export async function api<T>(path: string, opts: ApiOptions = {}): Promise<T> {
  const config = useRuntimeConfig()
  const auth = useAuthStore()
  const { auth: withAuth = true, ...rest } = opts

  const call = () =>
    $fetch<T>(path, {
      baseURL: config.public.apiBase as string,
      ...rest,
      headers: {
        ...(rest.headers as Record<string, string> | undefined),
        ...(withAuth && auth.accessToken ? { Authorization: `Bearer ${auth.accessToken}` } : {}),
      },
    } as any) as Promise<T>

  try {
    return await call()
  } catch (err: any) {
    const status: number = err?.response?.status ?? 0
    if (status === 401 && withAuth && auth.refreshToken) {
      refreshing ??= auth.refresh().finally(() => {
        refreshing = null
      })
      if (await refreshing) {
        try {
          return await call()
        } catch (again: any) {
          throw toApiError(again)
        }
      }
      auth.logout()
      if (import.meta.client) navigateTo('/auth/login')
    }
    throw toApiError(err)
  }
}

function toApiError(err: any): ApiError {
  if (err instanceof ApiError) return err
  const status: number = err?.response?.status ?? 0
  if (!status) return new ApiError(0, 'network', CODE_TEXT.network)
  const { code, message, detail } = messageFrom(status, err?.data)
  return new ApiError(status, code, message, detail)
}
