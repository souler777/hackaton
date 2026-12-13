import type { Updates } from '~/types/models'

let timer: ReturnType<typeof setInterval> | null = null
let last = ''
let lastNote = ''

/** bumps when something changed on the server — pages watch it to reload their own data */
export const useSyncTick = () => useState('sync-tick', () => 0)

/**
 * Live updates without a page reload: every few seconds ask GET /me/updates; when the signature changes,
 * refresh chats, works and notifications, and show the newest notification as a toast.
 */
export function useLiveSync(ms = 5000) {
  const tick = useSyncTick()
  const chats = useChatsStore()
  const pilots = usePilotsStore()
  const notifications = useNotificationsStore()
  const toast = useToast()

  async function check() {
    if (document.visibilityState !== 'visible') return
    let u: Updates
    try {
      u = await api<Updates>('/me/updates')
    } catch {
      return
    }
    if (!last) {
      last = u.signature
      lastNote = u.lastNotification || ''
      return
    }
    if (u.signature === last) return
    last = u.signature
    await Promise.allSettled([chats.fetchAll(), pilots.loaded ? pilots.fetchAll() : null, notifications.fetch()])
    if (u.lastNotification && u.lastNotification !== lastNote) toast.info(u.lastNotification)
    lastNote = u.lastNotification || ''
    tick.value++
  }

  function start() {
    if (timer) return
    last = ''
    check()
    timer = setInterval(check, ms)
    window.addEventListener('focus', check)
  }

  function stop() {
    if (timer) clearInterval(timer)
    timer = null
    window.removeEventListener('focus', check)
  }

  return { start, stop, check }
}
