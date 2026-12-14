const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8001'

export class ApiError extends Error {
  status: number
  detail: string

  constructor(status: number, detail: string) {
    super(detail)
    this.name = 'ApiError'
    this.status = status
    this.detail = detail
  }
}

async function parseError(response: Response): Promise<string> {
  try {
    const data = await response.json()
    // FastAPI: {"detail": "..."} или {"detail": [{...}]} (422)
    if (typeof data.detail === 'string') return data.detail
    if (Array.isArray(data.detail)) {
      return data.detail
        .map((e: { msg?: string }) => e.msg ?? JSON.stringify(e))
        .join('; ')
    }
    return JSON.stringify(data)
  } catch {
    return `HTTP ${response.status}`
  }
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const url = `${BASE_URL}${path}`
  const headers: Record<string, string> = {
    ...(options.body ? { 'Content-Type': 'application/json' } : {}),
    ...((options.headers as Record<string, string>) ?? {}),
  }

  let response: Response
  try {
    response = await fetch(url, { ...options, headers })
  } catch {
    throw new ApiError(0, 'Сервер недоступен. Проверьте, запущен ли backend.')
  }

  if (response.status === 204) {
    return undefined as T
  }

  if (!response.ok) {
    const detail = await parseError(response)
    throw new ApiError(response.status, detail)
  }

  return (await response.json()) as T
}

// Хелперы для удобства
export const api = {
  get: <T>(path: string) => apiRequest<T>(path, { method: 'GET' }),
  post: <T>(path: string, body?: unknown) =>
    apiRequest<T>(path, {
      method: 'POST',
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  put: <T>(path: string, body?: unknown) =>
    apiRequest<T>(path, {
      method: 'PUT',
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  patch: <T>(path: string, body?: unknown) =>
    apiRequest<T>(path, {
      method: 'PATCH',
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
  delete: (path: string) => apiRequest<void>(path, { method: 'DELETE' }),
}