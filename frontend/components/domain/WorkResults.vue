<script setup lang="ts">
import type { Deliverable, Pilot } from '~/types/models'

/**
 * Results of a work: the developer hands in files or a repository link, both sides download them and can ask
 * the AI to look. Code → full code review report; documents → compared with the goal of the work.
 */
const props = defineProps<{ pilot: Pilot; role: 'entrepreneur' | 'developer' }>()
const emit = defineEmits<{ changed: [items: Deliverable[]] }>()

const toast = useToast()
const tick = useSyncTick()

const items = ref<Deliverable[]>([])
const loading = ref(true)
const mode = ref<'file' | 'repo'>('file')
const file = ref<File | null>(null)
const repoUrl = ref('')
const note = ref('')
const adding = ref(false)
const busy = ref('')
const open = ref<string>('')
const dragging = ref(false)
const input = ref<HTMLInputElement | null>(null)

const canAdd = computed(() => props.role === 'developer' && ['active', 'awaiting_confirm'].includes(props.pilot.status))
const ready = computed(() => (mode.value === 'file' ? !!file.value : /^https?:\/\/\S+\.\S+/.test(repoUrl.value.trim())))

async function load() {
  try {
    items.value = await api<Deliverable[]>(`/pilots/${props.pilot.id}/deliverables`)
    emit('changed', items.value)
  } catch {
    /* list is optional on the card */
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(tick, load)
watch(() => props.pilot.id, load)

function pick(f?: File | null) {
  if (!f) return
  if (f.size > 50 * 1024 * 1024) {
    toast.error('Файл больше 50 МБ — загрузите в облако и пришлите ссылку')
    return
  }
  file.value = f
}

async function add() {
  if (!ready.value) return
  adding.value = true
  const form = new FormData()
  if (mode.value === 'file' && file.value) form.append('file', file.value)
  else form.append('repoUrl', repoUrl.value.trim())
  form.append('note', note.value.trim())
  try {
    const d = await api<Deliverable>(`/pilots/${props.pilot.id}/deliverables`, { method: 'POST', body: form })
    items.value = [...items.value, d]
    emit('changed', items.value)
    file.value = null
    repoUrl.value = ''
    note.value = ''
    if (input.value) input.value.value = ''
    toast.ok('Результат добавлен — заказчик увидит его в работе и в чате')
  } catch (e) {
    toast.error(e)
  } finally {
    adding.value = false
  }
}

async function review(d: Deliverable) {
  busy.value = d.id
  try {
    const next = await api<Deliverable>(`/deliverables/${d.id}/review`, { method: 'POST' })
    items.value = items.value.map((x) => (x.id === d.id ? next : x))
    open.value = d.id
    if (next.aiStatus === 'running') toast.info('AI проверяет код — обычно 3–5 минут. Отчёт появится здесь сам.')
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = ''
  }
}

async function download(d: Deliverable) {
  if (!d.file) return
  busy.value = `dl-${d.id}`
  try {
    await downloadFile(d.file)
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = ''
  }
}

// a running code review finishes on the server — check now and then while it is open
let poll: ReturnType<typeof setInterval> | null = null
watch(
  () => items.value.some((d) => d.aiStatus === 'running'),
  (running) => {
    if (poll) clearInterval(poll)
    poll = running ? setInterval(load, 8000) : null
  },
)
onBeforeUnmount(() => poll && clearInterval(poll))

function title(d: Deliverable) {
  if (d.kind === 'repo') return d.url?.replace(/^https?:\/\/(www\.)?/, '') || 'Репозиторий'
  return d.file?.name || 'Файл'
}

function coverageTone(p?: number) {
  if (p == null) return ''
  return p >= 70 ? 'pill--ok' : p >= 40 ? 'pill--warn' : 'pill--danger'
}
</script>

<template>
  <section class="card wr">
    <div class="wr__head">
      <div>
        <p class="eyebrow eyebrow--accent" style="margin: 0 0 4px">Результат работы · {{ items.length }}</p>
        <h3 class="h3" style="margin: 0">{{ role === 'developer' ? 'Что вы сдали' : 'Что прислал исполнитель' }}</h3>
      </div>
    </div>

    <UiSkeleton v-if="loading" :rows="1" :height="64" />
    <p v-else-if="!items.length" class="small muted" style="margin: 0">
      {{ role === 'developer' ? 'Пока ничего — добавьте файлы или ссылку на репозиторий ниже.' : 'Исполнитель ещё ничего не прислал. Файлы появятся здесь и в чате.' }}
    </p>

    <ul v-else class="wr__list">
      <li v-for="d in items" :key="d.id" class="wr__item">
        <div class="wr__row">
          <span class="wr__icon"><UiIcon :name="d.kind === 'repo' ? 'github' : 'doc'" :size="18" /></span>
          <div class="wr__body">
            <strong class="wr__name">{{ title(d) }}</strong>
            <p class="small muted" style="margin: 0">
              {{ shortDate(d.createdAt) }}<template v-if="d.file"> · {{ fileSize(d.file.size) }}</template>
            </p>
            <p v-if="d.note" class="small wr__note">{{ d.note }}</p>
          </div>
          <div class="wr__acts">
            <button v-if="d.file" type="button" class="btn btn--grey btn--sm" :class="{ 'is-loading': busy === `dl-${d.id}` }" @click="download(d)">Скачать</button>
            <a v-else-if="d.url" :href="d.url" target="_blank" rel="noopener noreferrer" class="btn btn--grey btn--sm">Открыть</a>
            <button
              v-if="d.aiStatus === 'none'"
              type="button"
              class="btn btn--dark btn--sm"
              :class="{ 'is-loading': busy === d.id }"
              @click="review(d)"
            >
              Разбор AI
            </button>
            <span v-else-if="d.aiStatus === 'running'" class="pill pill--solid"><span class="dot dot--live" /> AI смотрит</span>
            <NuxtLink v-else-if="d.reviewId && d.aiStatus === 'done'" :to="`/reviews/${d.reviewId}`" class="btn btn--sm">Отчёт AI →</NuxtLink>
            <button v-else-if="d.aiSummary" type="button" class="btn btn--sm" @click="open = open === d.id ? '' : d.id">
              {{ open === d.id ? 'Скрыть разбор' : 'Разбор AI' }}
            </button>
          </div>
        </div>

        <!-- AI look at a document -->
        <Transition name="fade">
          <div v-if="open === d.id && d.aiSummary && !d.reviewId" class="wr__ai">
            <p v-if="d.aiSummary.error" class="small" style="margin: 0; color: var(--warn)">{{ d.aiSummary.error }}</p>
            <template v-else>
              <div class="row" style="gap: 10px; margin-bottom: 8px">
                <span class="pill" :class="coverageTone(d.aiSummary.coveragePercent)">
                  Закрывает цель на {{ Math.round(d.aiSummary.coveragePercent || 0) }}%
                </span>
                <span class="small muted">по сравнению с целью: {{ pilot.kpi || 'не задана' }}</span>
              </div>
              <p style="margin: 0 0 8px">{{ d.aiSummary.summary }}</p>
              <div class="grid-2" style="gap: 10px">
                <div v-if="d.aiSummary.strengths?.length">
                  <p class="label" style="margin: 0 0 4px">Что есть</p>
                  <ul class="ticks small"><li v-for="x in d.aiSummary.strengths" :key="x">{{ x }}</li></ul>
                </div>
                <div v-if="d.aiSummary.gaps?.length">
                  <p class="label" style="margin: 0 0 4px">Чего не хватает</p>
                  <ul class="bullets small"><li v-for="x in d.aiSummary.gaps" :key="x">{{ x }}</li></ul>
                </div>
              </div>
            </template>
          </div>
        </Transition>
        <p v-if="d.aiStatus === 'failed' && d.reviewId" class="small" style="margin: 8px 0 0; color: var(--danger)">
          AI не смог проверить код. <NuxtLink :to="`/reviews/${d.reviewId}`" class="link">Подробнее</NuxtLink>
        </p>
      </li>
    </ul>

    <!-- hand in -->
    <form v-if="canAdd" class="wr__add" @submit.prevent="add">
      <div class="tabs">
        <button type="button" :class="{ 'is-active': mode === 'file' }" @click="mode = 'file'">Файл</button>
        <button type="button" :class="{ 'is-active': mode === 'repo' }" @click="mode = 'repo'">Репозиторий</button>
      </div>
      <div
        v-if="mode === 'file'"
        class="wr__drop"
        :class="{ 'is-over': dragging, 'has-file': file }"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="dragging = false; pick($event.dataTransfer?.files?.[0])"
      >
        <template v-if="file">
          <UiIcon name="doc" :size="18" class="text-accent" />
          <strong class="wr__name">{{ file.name }}</strong>
          <span class="small muted">{{ fileSize(file.size) }}</span>
          <button type="button" class="wr__x" aria-label="Убрать файл" @click="file = null">
            <UiIcon name="close" :size="14" />
          </button>
        </template>
        <template v-else>
          <span class="small muted">Перетащите файл или</span>
          <button type="button" class="btn btn--grey btn--sm" @click="input?.click()">выберите</button>
          <span class="small muted">· ZIP с кодом, документ, таблица — до 50 МБ</span>
        </template>
        <input ref="input" type="file" hidden @change="pick(($event.target as HTMLInputElement).files?.[0])" />
      </div>
      <input v-else v-model="repoUrl" class="input" type="url" placeholder="https://github.com/you/project" aria-label="Ссылка на репозиторий" />
      <div class="wr__note-row">
        <textarea v-model="note" rows="2" maxlength="4000" placeholder="Что сделано и как проверить результат" aria-label="Комментарий" />
        <UiVoiceButton @text="(t) => (note = note.trim() ? `${note.trim()} ${t}` : t)" />
      </div>
      <div class="row row--end">
        <button type="submit" class="btn btn--dark btn--sm" :class="{ 'is-loading': adding }" :disabled="!ready">Добавить к результату</button>
      </div>
    </form>
  </section>
</template>

<style scoped>
.wr {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.wr__list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.wr__item {
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 16px;
}

.wr__row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.wr__icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 38px;
  height: 38px;
  border-radius: 10px;
  background: var(--accent-soft);
  color: var(--accent);
}

.wr__body {
  flex: 1;
  min-width: 160px;
}

.wr__name {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.wr__note {
  margin: 4px 0 0;
  white-space: pre-wrap;
}

.wr__acts {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.wr__ai {
  margin-top: 12px;
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--surface-2);
}

.wr__add {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 14px;
  border-radius: 16px;
  background: var(--surface-2);
}

.wr__drop {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  min-height: 52px;
  padding: 10px 14px;
  border: 1.5px dashed var(--muted-2);
  border-radius: 12px;
  background: #fff;
}

.wr__drop.is-over {
  border-color: var(--accent);
  background: var(--accent-soft);
}

.wr__drop.has-file {
  border-style: solid;
}

.wr__drop .wr__name {
  flex: 1;
  min-width: 0;
}

.wr__x {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border: 0;
  border-radius: 50%;
  background: var(--danger-soft);
  color: var(--danger);
  cursor: pointer;
}

.wr__add .input {
  background: #fff;
}

.wr__note-row {
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.wr__note-row textarea {
  flex: 1;
  min-height: 60px;
  padding: 10px 14px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #fff;
  resize: vertical;
}
</style>
