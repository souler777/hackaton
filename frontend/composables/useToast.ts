export type Toast = { id: number; kind: 'ok' | 'error' | 'info'; text: string }

let seq = 0

/** Tiny global toast queue rendered by <ToastHost />. */
export function useToast() {
  const list = useState<Toast[]>('toasts', () => [])

  function push(text: string, kind: Toast['kind'] = 'info', ms = 4200) {
    const id = ++seq
    list.value = [...list.value, { id, kind, text }]
    setTimeout(() => dismiss(id), ms)
    return id
  }

  function dismiss(id: number) {
    list.value = list.value.filter((t) => t.id !== id)
  }

  return {
    list,
    dismiss,
    ok: (text: string) => push(text, 'ok'),
    info: (text: string) => push(text, 'info'),
    error: (e: unknown) => push(typeof e === 'string' ? e : errorText(e), 'error', 6000),
  }
}
