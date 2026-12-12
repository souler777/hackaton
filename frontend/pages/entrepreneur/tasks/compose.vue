<script setup lang="ts">
import type { TaskWrite } from '~/types/models'

definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Конструктор ТЗ — Ключ' })

const route = useRoute()
const router = useRouter()
const tasks = useTasksStore()
const toast = useToast()

const STEP_ICONS = ['target', 'chart', 'shield', 'flag', 'clock']

const taskId = ref<string>(typeof route.query.id === 'string' ? route.query.id : '')
const step = ref(Math.min(Math.max(Number(route.query.step) || 1, 1), roadmapSteps.length) - 1)
const reached = ref(step.value)
const saving = ref(false)
const loading = ref(false)
const questions = ref<{ text: string; apply?: string }[]>([])
const asking = ref(false)

const form = reactive({ title: '', industry: '', pain: '', constraints: '', kpi: '', expectedResult: '' })
let saved = { ...form }

const current = computed(() => roadmapSteps[step.value])
const field = computed(() => stepField[current.value.key])
const value = computed({
  get: () => form[field.value],
  set: (v: string) => {
    form[field.value] = v
  },
})

const count = computed(() => (current.value.key === 'problem' ? form.title.length + form.industry.length : value.value.length))
const enough = computed(() => {
  if (current.value.key === 'problem') return form.title.trim().length >= 8 && form.industry.trim().length >= 2
  return value.value.trim().length >= 40
})

/** live hint: the static step hint, sharpened by what is typed */
const hint = computed(() => {
  const s = current.value
  const v = value.value.trim()
  if (s.key === 'kpi' && v && !/\d/.test(v)) {
    return { title: 'Добавьте число', body: 'KPI без числа нельзя проверить — а значит, нельзя подтвердить пилот и выдать ключ. Укажите порог и выборку.' }
  }
  if (s.key === 'pains' && v && !/\d/.test(v)) {
    return { title: 'Добавьте исходную точку', body: 'Сколько сейчас теряете: часы, рубли, процент ошибок? Цифра поможет оценить KPI.' }
  }
  if (enough.value) return { title: 'Хорошая формулировка', body: 'Процесс и эффект ясны. Дальше проверю ключевые детали.' }
  return { title: s.aiTitle, body: s.aiBody }
})

onMounted(async () => {
  if (!taskId.value) return
  loading.value = true
  try {
    const t = tasks.byId(taskId.value) || (await tasks.fetchOne(taskId.value))
    Object.assign(form, {
      title: t.title,
      industry: t.industry,
      pain: t.pain,
      constraints: t.constraints,
      kpi: t.kpi,
      expectedResult: t.expectedResult,
    })
    saved = { ...form }
    reached.value = roadmapSteps.length - 1
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

function syncQuery() {
  router.replace({ query: { ...(taskId.value ? { id: taskId.value } : {}), step: String(step.value + 1) } })
}

async function save() {
  const diff: TaskWrite = {}
  for (const k of Object.keys(form) as (keyof typeof form)[]) {
    if (form[k] !== saved[k]) diff[k] = form[k]
  }
  if (!Object.keys(diff).length && taskId.value) return
  saving.value = true
  try {
    const t = taskId.value ? await tasks.patch(taskId.value, diff) : await tasks.create({ ...form })
    taskId.value = t.id
    saved = { ...form }
  } finally {
    saving.value = false
  }
}

async function go(i: number) {
  if (i > reached.value || i === step.value) return
  try {
    await save()
  } catch (e) {
    toast.error(e)
    return
  }
  questions.value = []
  step.value = i
  syncQuery()
}

async function next() {
  if (current.value.key === 'problem' && !form.title.trim()) {
    toast.error('Назовите задачу — хотя бы в двух словах')
    return
  }
  try {
    await save()
  } catch (e) {
    toast.error(e)
    return
  }
  if (step.value < roadmapSteps.length - 1) {
    questions.value = []
    step.value++
    reached.value = Math.max(reached.value, step.value)
    syncQuery()
    return
  }
  navigateTo(`/entrepreneur/tasks/${taskId.value}?check=1`)
}

function back() {
  if (step.value === 0) return navigateTo('/entrepreneur/tasks/new')
  go(step.value - 1)
}

/** AI rewrite suggestions for the field of the current step */
async function ask() {
  asking.value = true
  try {
    await save()
    if (!taskId.value) return
    const { suggestions } = await tasks.rewrite(taskId.value)
    const own = suggestions.filter((s) => s.field === field.value)
    const list = (own.length ? own : suggestions).slice(0, 3)
    questions.value = list.length
      ? list.map((s) => ({ text: `${s.reason} → «${s.suggestion}»`, apply: s.field === field.value ? s.suggestion : undefined }))
      : [{ text: 'AI не нашёл, что улучшить на этом шаге.' }]
  } catch (e) {
    toast.error(e)
  } finally {
    asking.value = false
  }
}
</script>

<template>
  <div class="page">
    <UiHero eyebrow="Конструктор ТЗ / AI" :title="'Сформулируем\nточную задачу.'" />

    <nav class="steps" aria-label="Шаги конструктора">
      <button
        v-for="(s, i) in roadmapSteps"
        :key="s.key"
        type="button"
        class="steps__item"
        :class="{ 'is-active': i === step, 'is-done': i < step, 'is-locked': i > reached }"
        :disabled="i > reached"
        :aria-current="i === step ? 'step' : undefined"
        @click="go(i)"
      >
        <span class="steps__n">{{ String(i + 1).padStart(2, '0') }}</span>
        <span class="steps__label">{{ s.label }}</span>
        <UiIcon :name="i < step ? 'check' : STEP_ICONS[i]" :size="18" class="steps__icon" />
      </button>
    </nav>

    <div class="grid-side">
      <Transition name="swap" mode="out-in">
        <section :key="step" class="card q">
          <p class="caps text-accent" style="margin: 0 0 12px">
            {{ String(step + 1).padStart(2, '0') }} / {{ String(roadmapSteps.length).padStart(2, '0') }}
          </p>
          <h2 class="h2">{{ current.question }}</h2>
          <p class="muted" style="margin: 0 0 18px">{{ current.subtitle }}</p>

          <UiSkeleton v-if="loading" :rows="1" :height="150" />
          <div v-else-if="current.key === 'problem'" class="grid-2">
            <div class="field">
              <label for="title">Название задачи</label>
              <input id="title" v-model="form.title" maxlength="1000" :placeholder="current.placeholder" />
            </div>
            <div class="field">
              <label for="industry">Отрасль</label>
              <input id="industry" v-model="form.industry" maxlength="200" placeholder="Логистика" />
            </div>
          </div>
          <div v-else class="field" style="margin: 0">
            <textarea v-model="value" :maxlength="current.key === 'kpi' ? 2000 : 1000" :placeholder="current.placeholder" :aria-label="current.question" />
          </div>

          <div class="q__meta">
            <span>{{ count }} / {{ current.key === 'kpi' ? 2000 : 1000 }}</span>
            <Transition name="fade" mode="out-in">
              <span :key="String(enough)" :class="enough ? 'text-accent' : 'muted'">
                {{ enough ? 'Достаточно деталей' : 'Добавьте деталей' }}
              </span>
            </Transition>
            <span v-if="saving" class="muted"><span class="dot dot--live" /> сохраняем</span>
          </div>
        </section>
      </Transition>

      <aside class="card card--dark tile ai">
        <span class="ai__diamond" />
        <div>
          <p class="eyebrow eyebrow--accent" style="color: #8fb0ff">AI / Подсказка</p>
          <Transition name="fade" mode="out-in">
            <div :key="hint.title">
              <h3 class="ai__title">{{ hint.title }}</h3>
              <p class="muted" style="margin: 0">{{ hint.body }}</p>
            </div>
          </Transition>
          <div class="ai__tags">
            <span v-for="t in current.tags" :key="t" class="caps">{{ t }}</span>
          </div>
          <Transition name="fade">
            <ul v-if="questions.length" class="bullets ai__qs">
              <li v-for="q in questions" :key="q.text">
                {{ q.text }}
                <button v-if="q.apply" type="button" class="ai__apply" @click="value = q.apply!; questions = []">Подставить</button>
              </li>
            </ul>
          </Transition>
          <button v-if="step > 0" type="button" class="btn btn--light btn--sm" :class="{ 'is-loading': asking }" style="margin-top: 18px" @click="ask">
            Улучшить с AI
          </button>
        </div>
      </aside>
    </div>

    <div class="row row--between">
      <button type="button" class="btn btn--grey" @click="back">← Назад</button>
      <button type="button" class="btn" :class="{ 'is-loading': saving }" @click="next">
        {{ step === roadmapSteps.length - 1 ? 'Проверить ТЗ' : 'Следующий шаг' }} <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.steps {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}

.steps__item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  min-height: 62px;
  padding: 10px 14px;
  border: 0;
  border-radius: 12px;
  background: var(--surface-3);
  color: var(--ink);
  text-align: left;
  cursor: pointer;
  transition:
    background-color 0.35s var(--ease),
    color 0.25s,
    transform 0.3s var(--ease);
}

.steps__item:hover:not(:disabled) {
  transform: translateY(-2px);
}

.steps__item.is-active {
  background: var(--accent);
  color: #fff;
}

.steps__item.is-done {
  background: var(--accent-soft);
}

.steps__item.is-locked {
  opacity: 0.55;
  cursor: not-allowed;
}

.steps__n {
  color: var(--accent);
  font-size: 11px;
  font-weight: 800;
}

.steps__item.is-active .steps__n {
  color: #cfdcff;
}

.steps__label {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
  letter-spacing: -0.03em;
}

.steps__icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
}

.q {
  min-height: 360px;
}

.q textarea {
  min-height: 150px;
}

.q__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  margin-top: 14px;
  color: var(--accent);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.ai {
  justify-content: flex-start;
  gap: 22px;
}

.ai__diamond {
  width: 30px;
  height: 30px;
  margin: 6px;
  border: 2.5px solid #fff;
  border-radius: 4px;
  transform: rotate(45deg);
  animation: spin-diamond 6s var(--ease) infinite;
}

.ai__title {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 500;
  line-height: 1.1;
  letter-spacing: -0.04em;
}

.ai__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
}

.ai__apply {
  display: inline-block;
  margin-left: 6px;
  padding: 2px 10px;
  border: 0;
  border-radius: 99px;
  background: var(--accent);
  color: #fff;
  font-size: 11px;
  font-weight: 800;
  cursor: pointer;
}

.ai__qs {
  margin-top: 16px;
  color: #d7d7da;
  font-size: 14px;
}

@media (max-width: 760px) {
  .steps {
    grid-template-columns: repeat(5, minmax(56px, 1fr));
    overflow-x: auto;
  }
  .steps__label,
  .steps__icon {
    display: none;
  }
}
</style>
