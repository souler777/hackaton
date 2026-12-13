<script setup lang="ts">
import type { Chat } from '~/types/models'

/**
 * Messages between the entrepreneur and the developer: chat list + open conversation.
 * The selected chat lives in ?id= so a notification or a button can open it directly.
 */
const props = defineProps<{ role: 'entrepreneur' | 'developer' }>()

const route = useRoute()
const router = useRouter()
const chats = useChatsStore()
const pilots = usePilotsStore()
const toast = useToast()

const loading = ref(!chats.loaded)
const text = ref('')
const sending = ref(false)
const starting = ref(false)
const feed = ref<HTMLElement | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)
const uploading = ref(false)
const downloading = ref('')
let timer: ReturnType<typeof setInterval> | null = null

const selectedId = computed(() => (typeof route.query.id === 'string' ? route.query.id : ''))
const current = computed<Chat | undefined>(() => chats.byId(selectedId.value))
const messages = computed(() => chats.messages[selectedId.value] || [])
const sorted = computed(() =>
  [...chats.items].sort((a, b) => (b.lastMessage?.createdAt || b.createdAt).localeCompare(a.lastMessage?.createdAt || a.createdAt)),
)

function other(c: Chat) {
  return props.role === 'entrepreneur' ? c.developer : c.entrepreneur
}

function status(c: Chat) {
  if (c.pilotStatus) return { text: PILOT_STATUS[c.pilotStatus], tone: c.pilotStatus === 'confirmed' ? 'pill--ok' : c.pilotStatus === 'failed' ? 'pill--warn' : 'pill--solid' }
  if (c.taskStatus && ['published', 'matching'].includes(c.taskStatus)) return { text: 'Обсуждение', tone: 'pill--accent' }
  return { text: c.taskStatus ? TASK_STATUS[c.taskStatus] : 'Обсуждение', tone: '' }
}

const canStart = computed(
  () => props.role === 'entrepreneur' && current.value && !current.value.pilotId && ['published', 'matching'].includes(current.value.taskStatus || ''),
)

function timeOf(iso: string) {
  const d = new Date(iso)
  const today = new Date().toDateString() === d.toDateString()
  return today
    ? d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
    : d.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
}

async function scrollDown() {
  await nextTick()
  if (feed.value) feed.value.scrollTop = feed.value.scrollHeight
}

async function refresh() {
  if (!selectedId.value) return
  try {
    const fresh = await chats.loadMessages(selectedId.value)
    if (fresh.length) scrollDown()
  } catch {
    /* next tick will retry */
  }
}

async function openChat(id: string) {
  router.replace({ query: { ...route.query, id } })
}

watch(
  selectedId,
  async (id) => {
    if (!id) return
    if (!chats.byId(id)) await chats.fetchOne(id).catch((e) => toast.error(e))
    await refresh()
    scrollDown()
  },
  { immediate: true },
)

onMounted(async () => {
  try {
    await chats.fetchAll()
    // desktop: open the latest conversation right away
    if (!selectedId.value && sorted.value[0] && window.matchMedia('(min-width: 861px)').matches) openChat(sorted.value[0].id)
  } finally {
    loading.value = false
  }
  timer = setInterval(() => {
    if (document.visibilityState === 'visible') refresh()
  }, 4000)
})
onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
})

async function send() {
  const body = text.value.trim()
  if (!body || !selectedId.value) return
  sending.value = true
  try {
    await chats.send(selectedId.value, body)
    text.value = ''
    scrollDown()
  } catch (e) {
    toast.error(e)
  } finally {
    sending.value = false
  }
}

async function attach(file?: File | null) {
  if (!file || !selectedId.value) return
  if (file.size > 50 * 1024 * 1024) {
    toast.error('Файл больше 50 МБ — пришлите ссылкой на облако')
    return
  }
  uploading.value = true
  try {
    await chats.sendFile(selectedId.value, file, text.value.trim())
    text.value = ''
    scrollDown()
  } catch (e) {
    toast.error(e)
  } finally {
    uploading.value = false
    if (fileInput.value) fileInput.value.value = ''
  }
}

async function download(f: { id: string; name: string; size: number; mime: string; createdAt: string }) {
  downloading.value = f.id
  try {
    await downloadFile(f)
  } catch (e) {
    toast.error(e)
  } finally {
    downloading.value = ''
  }
}

function dictate(t: string) {
  text.value = text.value.trim() ? `${text.value.trim()} ${t}` : t
}

function onKey(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    send()
  }
}

async function startWork() {
  const c = current.value
  if (!c) return
  starting.value = true
  try {
    await pilots.create({ taskId: c.taskId, developerId: c.developer.id })
    await chats.fetchOne(c.id)
    await refresh()
    toast.ok('Работа началась. Исполнитель получил уведомление.')
  } catch (e) {
    toast.error(e)
  } finally {
    starting.value = false
  }
}
</script>

<template>
  <div class="cv" :class="{ 'has-open': !!selectedId }">
    <!-- list -->
    <aside class="cv__list card">
      <div class="cv__list-head">
        <h1 class="h2" style="margin: 0">Сообщения</h1>
        <span v-if="chats.unread" class="pill pill--solid">{{ chats.unread }} новых</span>
      </div>
      <UiSkeleton v-if="loading" :rows="4" :height="64" />
      <div v-else-if="sorted.length" class="cv__items">
        <button
          v-for="c in sorted"
          :key="c.id"
          type="button"
          class="cv__item"
          :class="{ 'is-active': c.id === selectedId }"
          @click="openChat(c.id)"
        >
          <span class="cv__ava">{{ initialsOf(other(c).name) }}</span>
          <span class="cv__item-body">
            <span class="cv__item-top">
              <strong>{{ other(c).name }}</strong>
              <small>{{ timeOf(c.lastMessage?.createdAt || c.createdAt) }}</small>
            </span>
            <span class="cv__task">{{ c.taskTitle }}</span>
            <span class="cv__preview">{{ c.lastMessage ? (c.lastMessage.mine ? 'Вы: ' : '') + c.lastMessage.text : 'Нет сообщений' }}</span>
          </span>
          <span v-if="c.unreadCount" class="cv__badge">{{ c.unreadCount }}</span>
        </button>
      </div>
      <div v-else class="cv__empty">
        <UiIcon name="chat" :size="28" class="text-accent" />
        <p style="margin: 10px 0 0; font-weight: 700">Пока нет переписки</p>
        <p class="small muted" style="margin: 4px 0 12px">
          {{ role === 'entrepreneur' ? 'Напишите разработчику из подборки по своей задаче.' : 'Откликнитесь на заказ — заказчик увидит сообщение здесь.' }}
        </p>
        <NuxtLink :to="role === 'entrepreneur' ? '/entrepreneur/tasks' : '/developer/orders'" class="btn btn--sm">
          {{ role === 'entrepreneur' ? 'К задачам' : 'К заказам' }}
        </NuxtLink>
      </div>
    </aside>

    <!-- conversation -->
    <section class="cv__chat card">
      <template v-if="current">
        <header class="cv__head">
          <button type="button" class="cv__back" aria-label="К списку чатов" @click="router.replace({ query: {} })">
            <UiIcon name="arrow-left" :size="18" />
          </button>
          <span class="cv__ava cv__ava--lg">{{ initialsOf(other(current).name) }}</span>
          <div style="min-width: 0; flex: 1">
            <strong class="cv__name">{{ other(current).name }}</strong>
            <NuxtLink
              :to="role === 'entrepreneur' ? `/entrepreneur/tasks/${current.taskId}` : `/developer/orders/${current.taskId}`"
              class="cv__tasklink"
            >
              {{ current.taskTitle }}
            </NuxtLink>
          </div>
          <span class="pill" :class="status(current).tone">{{ status(current).text }}</span>
        </header>

        <div class="cv__actions">
          <template v-if="role === 'entrepreneur'">
            <NuxtLink :to="`/developers/${current.developer.id}?taskId=${current.taskId}`" class="btn btn--grey btn--sm">Профиль исполнителя</NuxtLink>
            <button v-if="canStart" type="button" class="btn btn--sm" :class="{ 'is-loading': starting }" @click="startWork">
              Начать работу с исполнителем <UiIcon name="arrow" :size="14" class="arrow" />
            </button>
            <NuxtLink v-else-if="current.pilotId" to="/entrepreneur/pilots" class="btn btn--dark btn--sm">Ход работы →</NuxtLink>
          </template>
          <template v-else>
            <NuxtLink v-if="current.pilotId" to="/developer/pilots" class="btn btn--dark btn--sm">
              {{ current.pilotStatus === 'active' ? 'Сдать результат →' : 'Ход работы →' }}
            </NuxtLink>
            <span v-else class="small muted">Договоритесь о деталях — заказчик сам начнёт работу с вами.</span>
          </template>
        </div>

        <div ref="feed" class="cv__feed">
          <p v-if="!messages.length" class="cv__hint">Напишите первое сообщение: что сделаете, какие данные нужны, когда начнёте.</p>
          <template v-for="m in messages" :key="m.id">
            <p v-if="m.senderRole === 'system'" class="cv__system">{{ m.text }}</p>
            <div v-else class="cv__msg" :class="{ 'is-mine': m.mine }">
              <button v-if="m.file" type="button" class="cv__file" :class="{ 'is-loading': downloading === m.file.id }" @click="download(m.file)">
                <UiIcon name="doc" :size="18" />
                <span class="cv__file-name">{{ m.file.name }}</span>
                <small>{{ fileSize(m.file.size) }} · скачать</small>
              </button>
              <p v-if="m.text">{{ m.text }}</p>
              <small>{{ timeOf(m.createdAt) }}</small>
            </div>
          </template>
        </div>

        <form class="cv__composer" @submit.prevent="send">
          <button
            type="button"
            class="cv__attach"
            :class="{ 'is-busy': uploading }"
            :disabled="uploading"
            aria-label="Прикрепить файл"
            title="Прикрепить файл (до 50 МБ)"
            @click="fileInput?.click()"
          >
            <span v-if="uploading" class="cv__spin" />
            <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
              <path d="M21 11.5 12.5 20a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L10.2 17.7a1.7 1.7 0 0 1-2.4-2.4L15.5 7.6" />
            </svg>
          </button>
          <input ref="fileInput" type="file" hidden @change="attach(($event.target as HTMLInputElement).files?.[0])" />
          <textarea
            v-model="text"
            rows="1"
            maxlength="4000"
            placeholder="Сообщение…"
            title="Enter — отправить, Shift+Enter — новая строка"
            aria-label="Текст сообщения"
            @keydown="onKey"
          />
          <UiVoiceButton @text="dictate" />
          <button type="submit" class="btn" :class="{ 'is-loading': sending }" :disabled="!text.trim()" aria-label="Отправить">
            <UiIcon name="arrow" :size="18" />
          </button>
        </form>
      </template>
      <div v-else class="cv__placeholder">
        <UiIcon name="chat" :size="34" />
        <p>Выберите чат слева</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.cv {
  display: grid;
  grid-template-columns: minmax(260px, 340px) minmax(0, 1fr);
  gap: 14px;
  height: calc(100vh - 150px);
  min-height: 520px;
  padding: 14px 0 40px;
}

.cv__list,
.cv__chat {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 18px;
}

.cv__list-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}

.cv__items {
  display: flex;
  flex-direction: column;
  gap: 4px;
  overflow-y: auto;
  margin: 0 -6px;
  padding: 0 6px;
}

.cv__item {
  position: relative;
  display: flex;
  gap: 12px;
  width: 100%;
  padding: 12px;
  border: 0;
  border-radius: 14px;
  background: transparent;
  text-align: left;
  cursor: pointer;
  transition: background-color 0.2s;
}

.cv__item:hover {
  background: var(--surface-2);
}

.cv__item.is-active {
  background: var(--accent-soft);
}

.cv__ava {
  display: grid;
  place-items: center;
  flex: none;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--dark);
  color: #fff;
  font-size: 13px;
  font-weight: 800;
}

.cv__ava--lg {
  width: 44px;
  height: 44px;
}

.cv__item-body {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.cv__item-top {
  display: flex;
  justify-content: space-between;
  gap: 8px;
}

.cv__item-top strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__item-top small {
  flex: none;
  color: var(--muted);
  font-size: 11px;
}

.cv__task {
  color: var(--accent);
  font-size: 12px;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__preview {
  color: var(--muted);
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__badge {
  position: absolute;
  right: 12px;
  bottom: 12px;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  border-radius: 10px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
  line-height: 20px;
  text-align: center;
}

.cv__empty {
  padding: 24px 8px;
  text-align: center;
}

.cv__empty :deep(svg) {
  margin: 0 auto;
}

.cv__head {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line);
}

.cv__back {
  display: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 0;
  border-radius: 50%;
  background: var(--surface-2);
  cursor: pointer;
}

.cv__name {
  display: block;
  font-size: 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__tasklink {
  display: block;
  color: var(--accent);
  font-size: 13px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__tasklink:hover {
  text-decoration: underline;
}

.cv__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  padding: 12px 0;
}

.cv__feed {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 12px 4px;
  border-radius: 16px;
  background: var(--bg);
}

.cv__hint,
.cv__system {
  align-self: center;
  max-width: 80%;
  margin: 4px 0;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  color: var(--muted);
  font-size: 12px;
  text-align: center;
}

.cv__msg {
  align-self: flex-start;
  max-width: min(78%, 560px);
  padding: 10px 14px;
  border-radius: 18px 18px 18px 6px;
  background: #fff;
  border: 1px solid var(--line);
}

.cv__msg p {
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.cv__msg small {
  display: block;
  margin-top: 4px;
  color: var(--muted);
  font-size: 11px;
  text-align: right;
}

.cv__msg.is-mine {
  align-self: flex-end;
  border-color: transparent;
  border-radius: 18px 18px 6px 18px;
  background: var(--accent);
  color: #fff;
}

.cv__msg.is-mine small {
  color: rgba(255, 255, 255, 0.75);
}

.cv__file {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 2px 10px;
  width: 100%;
  margin-bottom: 6px;
  padding: 8px 12px;
  border: 0;
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--ink);
  text-align: left;
  cursor: pointer;
}

.cv__file :deep(svg) {
  grid-row: span 2;
  color: var(--accent);
}

.cv__file-name {
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cv__file small {
  color: var(--muted);
  font-size: 11px;
  text-align: left !important;
}

.is-mine .cv__file {
  background: rgba(255, 255, 255, 0.16);
  color: #fff;
}

.is-mine .cv__file :deep(svg),
.is-mine .cv__file small {
  color: rgba(255, 255, 255, 0.85);
}

.cv__file.is-loading {
  opacity: 0.6;
  pointer-events: none;
}

.cv__attach {
  display: grid;
  place-items: center;
  flex: none;
  width: 40px;
  height: 46px;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}

.cv__attach:hover {
  color: var(--accent);
}

.cv__spin {
  width: 16px;
  height: 16px;
  border: 2px solid var(--accent);
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

.cv__composer {
  display: flex;
  gap: 8px;
  align-items: center;
  padding-top: 12px;
}

.cv__composer textarea {
  flex: 1;
  min-height: 46px;
  max-height: 160px;
  padding: 12px 16px;
  border: 1px solid var(--line);
  border-radius: 22px;
  background: var(--surface-2);
  resize: none;
  field-sizing: content;
}

.cv__composer textarea:focus {
  outline: none;
  border-color: var(--accent);
  background: #fff;
}

.cv__composer .btn {
  width: 46px;
  padding: 0;
}

.cv__placeholder {
  display: grid;
  place-items: center;
  align-content: center;
  gap: 10px;
  flex: 1;
  color: var(--muted);
}

@media (max-width: 860px) {
  .cv {
    grid-template-columns: minmax(0, 1fr);
    height: calc(100dvh - 120px);
    min-height: 420px;
    padding-bottom: 14px;
  }
  .cv.has-open .cv__list,
  .cv:not(.has-open) .cv__chat {
    display: none;
  }
  .cv__back {
    display: grid;
  }
  .cv__head .pill {
    display: none;
  }
  .cv__list,
  .cv__chat {
    padding: 14px;
  }
  .cv__msg {
    max-width: 88%;
  }
}
</style>
