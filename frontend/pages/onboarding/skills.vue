<script setup lang="ts">
/** Developer proofs: a GitHub repo or a ZIP goes to the AI code review (POST /code-reviews[/upload]). */
definePageMeta({ layout: 'auth' })
useHead({ title: 'Доказательства опыта — Ключ' })

const dev = useDeveloperStore()
const toast = useToast()
const auth = useAuthStore()

const mode = ref<'github' | 'zip'>('github')
const repo = ref('')
const file = ref<File | null>(null)
const consent = ref(true)
const dragging = ref(false)
const busy = ref(false)
const error = ref('')
const input = ref<HTMLInputElement | null>(null)

onMounted(() => {
  if (auth.role !== 'developer') navigateTo(auth.homePath, { replace: true })
})

function pickFile(f?: File | null) {
  error.value = ''
  if (!f) return
  if (!/\.zip$/i.test(f.name)) {
    error.value = 'Нужен ZIP-архив проекта'
    return
  }
  file.value = f
  mode.value = 'zip'
}

function onDrop(e: DragEvent) {
  dragging.value = false
  pickFile(e.dataTransfer?.files?.[0])
}

const sizeLabel = computed(() => (file.value ? `${(file.value.size / 1024 / 1024).toFixed(1)} МБ` : ''))
const canStart = computed(() => consent.value && (mode.value === 'github' ? /github\.com\/[^/]+\/[^/]+/i.test(repo.value) : !!file.value))

async function start() {
  error.value = ''
  busy.value = true
  try {
    const review = mode.value === 'github' ? await dev.startGithubReview(repo.value.trim()) : await dev.startUploadReview(file.value!)
    navigateTo({ path: '/onboarding/review', query: { id: review.id } })
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}

function skip() {
  toast.info('Добавить проекты можно позже в профиле')
  navigateTo('/onboarding/done')
}
</script>

<template>
  <div>
    <p class="eyebrow">Доказательства опыта</p>
    <h1 class="display title-in"><span><span>Покажите, что</span></span><span><span>вы умеете</span></span></h1>
    <p class="lead">AI проверит код и составит профиль компетенций. Оценки ставит сервер по фактам, а не модель.</p>

    <div class="tabs" style="margin-top: 28px">
      <button type="button" :class="{ 'is-active': mode === 'github' }" @click="mode = 'github'">GitHub</button>
      <button type="button" :class="{ 'is-active': mode === 'zip' }" @click="mode = 'zip'">ZIP-архив</button>
    </div>

    <Transition name="fade" mode="out-in">
      <div v-if="mode === 'github'" key="gh" class="drop" style="margin-top: 14px">
        <span class="drop__icon"><UiIcon name="github" :size="30" /></span>
        <h2 class="h2">Ссылка на репозиторий</h2>
        <input v-model="repo" class="input drop__input" type="url" placeholder="https://github.com/you/project" />
        <p class="small muted" style="margin: 10px 0 0">Публичный репозиторий. Приватные — архивом.</p>
      </div>
      <div
        v-else
        key="zip"
        class="drop"
        :class="{ 'is-over': dragging }"
        style="margin-top: 14px"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="onDrop"
      >
        <span class="drop__icon"><UiIcon name="upload" :size="30" /></span>
        <h2 class="h2">Перетащите проект сюда</h2>
        <p class="muted" style="margin: 0 0 16px">ZIP-архив с кодом · до 50 МБ</p>
        <button type="button" class="btn btn--dark" @click="input?.click()">Выбрать файл</button>
        <input ref="input" type="file" accept=".zip" hidden @change="pickFile(($event.target as HTMLInputElement).files?.[0])" />
      </div>
    </Transition>

    <Transition name="fade">
      <div v-if="file && mode === 'zip'" class="file-row">
        <UiIcon name="doc" :size="22" class="text-accent" />
        <div style="flex: 1">
          <strong>{{ file.name }}</strong>
          <p class="small muted" style="margin: 0">{{ sizeLabel }} · готов к проверке</p>
        </div>
        <span class="pill pill--accent">Готово</span>
      </div>
    </Transition>

    <label class="check" style="margin-top: 18px">
      <input v-model="consent" type="checkbox" />
      Согласен отправить код на AI-анализ. Код не публикуется, в профиле видна только оценка.
    </label>

    <p v-if="error" class="form-error" style="margin-top: 14px">{{ error }}</p>

    <div class="row row--end" style="margin-top: 24px">
      <button type="button" class="btn btn--grey" @click="skip">Пропустить</button>
      <button type="button" class="btn" :class="{ 'is-loading': busy }" :disabled="!canStart" @click="start">
        Проверить <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.drop {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 34px 24px;
  border: 1.5px dashed var(--ink-2);
  border-radius: var(--r);
  background: var(--surface-2);
  text-align: center;
  transition:
    background-color 0.25s,
    border-color 0.25s,
    transform 0.3s var(--ease);
}

.drop.is-over {
  border-color: var(--accent);
  background: var(--accent-soft);
  transform: scale(1.01);
}

.drop__icon {
  margin-bottom: 12px;
  color: var(--accent);
  animation: float 3s ease-in-out infinite;
}

.drop__input {
  max-width: 520px;
  background: #fff;
  text-align: center;
}

.file-row {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 14px;
  padding: 14px 18px;
  border-radius: 16px;
  background: var(--surface-2);
}
</style>
