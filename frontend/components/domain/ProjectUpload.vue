<script setup lang="ts">
import type { CodeReview } from '~/types/models'

/**
 * Send a project to the AI code review: a GitHub link or a ZIP archive.
 * Several projects can be sent one after another — they are checked in the background.
 */
const emit = defineEmits<{ started: [review: CodeReview] }>()

const dev = useDeveloperStore()
const toast = useToast()

const mode = ref<'github' | 'zip'>('github')
const repo = ref('')
const file = ref<File | null>(null)
const consent = ref(true)
const dragging = ref(false)
const busy = ref(false)
const error = ref('')
const input = ref<HTMLInputElement | null>(null)

const MAX_MB = 50

function pickFile(f?: File | null) {
  error.value = ''
  if (!f) return
  if (!/\.zip$/i.test(f.name)) {
    error.value = 'Нужен ZIP-архив проекта'
    return
  }
  if (f.size > MAX_MB * 1024 * 1024) {
    error.value = `Архив больше ${MAX_MB} МБ — уберите из него node_modules, сборки и данные`
    return
  }
  file.value = f
  mode.value = 'zip'
}

function clearFile() {
  file.value = null
  error.value = ''
  if (input.value) input.value.value = ''
}

function onDrop(e: DragEvent) {
  dragging.value = false
  pickFile(e.dataTransfer?.files?.[0])
}

const sizeLabel = computed(() => (file.value ? `${(file.value.size / 1024 / 1024).toFixed(1)} МБ` : ''))
const repoOk = computed(() => /github\.com\/[^/\s]+\/[^/\s]+/i.test(repo.value))
const canStart = computed(() => consent.value && (mode.value === 'github' ? repoOk.value : !!file.value))

/** the same repository twice makes no sense — say so before the server does */
const duplicate = computed(() => {
  if (mode.value !== 'github' || !repoOk.value) return null
  const key = repo.value.toLowerCase().match(/github\.com\/([^/\s]+\/[^/\s#?]+)/)?.[1]?.replace(/\.git$/, '')
  return dev.reviews.find((r) => r.status !== 'failed' && r.source === 'github' && r.name.toLowerCase() === key) || null
})

async function start() {
  if (!canStart.value || duplicate.value) return
  error.value = ''
  busy.value = true
  try {
    const review = mode.value === 'github' ? await dev.startGithubReview(repo.value.trim()) : await dev.startUploadReview(file.value!)
    toast.ok(`«${review.name}» в очереди на проверку — можно добавить ещё`)
    repo.value = ''
    clearFile()
    emit('started', review)
  } catch (e) {
    error.value =
      e instanceof ApiError && e.code === 'network' && mode.value === 'zip'
        ? 'Архив не дошёл до сервера. Проверьте интернет; если архив большой — уберите из него лишние файлы и попробуйте снова.'
        : errorText(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="pu">
    <div class="tabs">
      <button type="button" :class="{ 'is-active': mode === 'github' }" @click="mode = 'github'">GitHub</button>
      <button type="button" :class="{ 'is-active': mode === 'zip' }" @click="mode = 'zip'">ZIP-архив</button>
    </div>

    <Transition name="fade" mode="out-in">
      <form v-if="mode === 'github'" key="gh" class="drop" @submit.prevent="start">
        <span class="drop__icon"><UiIcon name="github" :size="28" /></span>
        <p class="drop__title">Ссылка на репозиторий</p>
        <input v-model="repo" class="input drop__input" type="url" placeholder="https://github.com/you/project" aria-label="Ссылка на GitHub" />
        <p v-if="duplicate" class="small" style="margin: 10px 0 0; color: var(--warn)">
          Этот репозиторий уже {{ duplicate.status === 'done' ? 'проверен' : 'в очереди' }} — второй раз добавлять не нужно.
        </p>
        <p v-else class="small muted" style="margin: 10px 0 0">Публичный репозиторий. Приватный — загрузите архивом.</p>
      </form>

      <div v-else key="zip">
        <div v-if="file" class="file-row">
          <UiIcon name="doc" :size="22" class="text-accent" />
          <div style="flex: 1; min-width: 0">
            <strong class="file-row__name">{{ file.name }}</strong>
            <p class="small muted" style="margin: 0">{{ sizeLabel }} · готов к проверке</p>
          </div>
          <button type="button" class="btn btn--grey btn--sm" @click="input?.click()">Заменить</button>
          <button type="button" class="file-row__x" aria-label="Убрать архив" title="Убрать архив" @click="clearFile">
            <UiIcon name="close" :size="16" />
          </button>
        </div>
        <div
          v-else
          class="drop"
          :class="{ 'is-over': dragging }"
          @dragover.prevent="dragging = true"
          @dragleave="dragging = false"
          @drop.prevent="onDrop"
        >
          <span class="drop__icon"><UiIcon name="upload" :size="28" /></span>
          <p class="drop__title">Перетащите архив сюда</p>
          <p class="small muted" style="margin: 0 0 14px">ZIP с кодом · до {{ MAX_MB }} МБ</p>
          <button type="button" class="btn btn--dark btn--sm" @click="input?.click()">Выбрать файл</button>
        </div>
        <input ref="input" type="file" accept=".zip" hidden @change="pickFile(($event.target as HTMLInputElement).files?.[0])" />
      </div>
    </Transition>

    <label class="check">
      <input v-model="consent" type="checkbox" />
      Согласен отправить код на AI-анализ. Код не публикуется, в профиле видна только оценка.
    </label>

    <p v-if="error" class="form-error">{{ error }}</p>

    <div class="pu__foot">
      <slot name="secondary" />
      <button type="button" class="btn" :class="{ 'is-loading': busy }" :disabled="!canStart || !!duplicate" @click="start">
        Отправить на проверку <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.pu {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.drop {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 26px 20px;
  border: 1.5px dashed var(--ink-2);
  border-radius: var(--r);
  background: var(--surface-2);
  text-align: center;
  transition:
    background-color 0.25s,
    border-color 0.25s;
}

.drop.is-over {
  border-color: var(--accent);
  background: var(--accent-soft);
}

.drop__icon {
  margin-bottom: 8px;
  color: var(--accent);
}

.drop__title {
  margin: 0 0 12px;
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 600;
  letter-spacing: -0.04em;
}

.drop__input {
  width: 100%;
  max-width: 520px;
  background: #fff;
  text-align: center;
}

.file-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--surface-2);
}

.file-row__name {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-row__x {
  display: grid;
  place-items: center;
  flex: none;
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 50%;
  background: #fff;
  color: var(--danger);
  cursor: pointer;
}

.file-row__x:hover {
  background: var(--danger-soft);
}

@media (max-width: 560px) {
  .file-row {
    flex-wrap: wrap;
  }
  .file-row > div {
    flex-basis: calc(100% - 40px) !important;
  }
}

.pu__foot {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 10px;
}
</style>
