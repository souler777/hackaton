export class ApiError extends Error {
  status: number
  body: unknown

  constructor(status: number, message: string, body?: unknown) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.body = body
  }
}

type TokenBundle = {
  accessToken: string | null
  refreshToken: string | null
}

const TOKEN_KEY = 'kluch-tokens'

function readTokens(): TokenBundle {
  if (!import.meta.client) return { accessToken: null, refreshToken: null }
  try {
    const raw = localStorage.getItem(TOKEN_KEY)
    if (!raw) return { accessToken: null, refreshToken: null }
    const parsed = JSON.parse(raw) as TokenBundle
    return {
      accessToken: parsed.accessToken || null,
      refreshToken: parsed.refreshToken || null,
    }
  } catch {
    return { accessToken: null, refreshToken: null }
  }
}

function writeTokens(tokens: TokenBundle) {
  if (!import.meta.client) return
  if (!tokens.accessToken && !tokens.refreshToken) {
    localStorage.removeItem(TOKEN_KEY)
    return
  }
  localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens))
}

let refreshPromise: Promise<boolean> | null = null

export function useApi() {
  const config = useRuntimeConfig()
  const base = String(config.public.apiBase || '').replace(/\/$/, '')

  function getTokens() {
    return readTokens()
  }

  function setTokens(accessToken: string, refreshToken: string) {
    writeTokens({ accessToken, refreshToken })
  }

  function clearTokens() {
    writeTokens({ accessToken: null, refreshToken: null })
  }

  async function tryRefresh(): Promise<boolean> {
    const { refreshToken } = readTokens()
    if (!refreshToken) return false
    try {
      const data = await $fetch<{ accessToken: string; refreshToken: string }>(
        `${base}/auth/refresh`,
        {
          method: 'POST',
          body: { refreshToken },
        },
      )
      setTokens(data.accessToken, data.refreshToken)
      return true
    } catch {
      clearTokens()
      return false
    }
  }

  async function api<T>(
    path: string,
    opts: {
      method?: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE'
      body?: unknown
      query?: Record<string, string | number | boolean | undefined>
      auth?: boolean
      _retried?: boolean
    } = {},
  ): Promise<T> {
    const method = opts.method || 'GET'
    const auth = opts.auth !== false
    const headers: Record<string, string> = {}
    if (auth) {
      const { accessToken } = readTokens()
      if (accessToken) headers.Authorization = `Bearer ${accessToken}`
    }

    try {
      return await $fetch<T>(`${base}${path.startsWith('/') ? path : `/${path}`}`, {
        method,
        body: opts.body as BodyInit | Record<string, unknown> | null | undefined,
        query: opts.query,
        headers,
      })
    } catch (err: unknown) {
      const status =
        typeof err === 'object' && err && 'statusCode' in err
          ? Number((err as { statusCode: number }).statusCode)
          : typeof err === 'object' && err && 'status' in err
            ? Number((err as { status: number }).status)
            : 0
      const data =
        typeof err === 'object' && err && 'data' in err ? (err as { data: unknown }).data : undefined

      if (status === 401 && auth && !opts._retried) {
        if (!refreshPromise) refreshPromise = tryRefresh().finally(() => { refreshPromise = null })
        const ok = await refreshPromise
        if (ok) return api<T>(path, { ...opts, _retried: true })
      }

      const detail =
        typeof data === 'object' && data && 'detail' in data
          ? String((data as { detail: unknown }).detail)
          : status
            ? `HTTP ${status}`
            : 'network_error'
      throw new ApiError(status || 0, detail, data)
    }
  }

  return { api, getTokens, setTokens, clearTokens, base }
}
