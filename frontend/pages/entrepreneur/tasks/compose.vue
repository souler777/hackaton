<script setup lang="ts">
import type { TaskRewriteSuggestion, TaskWrite } from '~/types/models'
import type { TaskField } from '~/utils/roadmap'

definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Новая задача — Ключ' })

const route = useRoute()
const router = useRouter()
const tasks = useTasksStore()
const toast = useToast()

const STEP_ICONS = ['target', 'shield', 'flag']
type Form = { title: string; industry: string; pain: string; constraints: string; kpi: string; expectedResult: string; budget: number | null }

const taskId = ref<string>(typeof route.query.id === 'string' ? route.query.id : '')
const step = ref(Math.min(Math.max(Number(route.query.step) || 1, 1), roadmapSteps.length) - 1)
const reached = ref(step.value)
const saving = ref(false)
const savedAt = ref<number | null>(null)
const loading = ref(false)
const status = ref<string>('draft')

const form = reactive<Form>({ title: '', industry: '', pain: '', constraints: '', kpi: '', expectedResult: '', budget: null })
let saved: Form = { ...form }

const current = computed(() => roadmapSteps[step.value])
const isDraft = computed(() => status.value === 'draft' || status.value === 'expired')
const tone = computed(() => stepTone(current.value.key, form))
const toneText = computed(() => TONE_TEXT[tone.value])

// ---------- budget as a formatted text field ----------
const budgetText = computed({
  get: () => (form.budget ? form.budget.toLocaleString('ru-RU') : ''),
  set: (v: string) => {
    const n = Number(v.replace(/\D/g, '').slice(0, 10))
    form.budget = n > 0 ? n : null
  },
})

// ---------- small «forms» the AI panel offers when a number is missing ----------
const painCalc = reactive({ amount: '', unit: PAIN_UNITS[0] })
const resultCalc = reactive({ metric: '', dir: 'не меньше', value: '', unit: RESULT_UNITS[0], sample: '' })
const termCalc = reactive({ value: '', unit: DEADLINE_UNITS[0], deliverable: DELIVERABLES[0] })

const needPainNumber = computed(() => current.value.key === 'problem' && form.pain.trim().length > 0 && !measured(form.pain))
const needResultNumber = computed(() => current.value.key === 'result' && !/\d/.test(form.kpi))
const needTerm = computed(() => current.value.key === 'result' && !/\d+\s*(дн|день|недел|нед|месяц|мес)/i.test(form.expectedResult))

function sentence(base: string, add: string) {
  const b = base.trim().replace(/[.\s]+$/, '')
  return b ? `${b}. ${add}` : add
}

function insertPain() {
  if (!painCalc.amount) return
  form.pain = sentence(form.pain, `Сейчас это ${painCalc.amount} ${painCalc.unit}.`)
  painCalc.amount = ''
}

function insertResult() {
  if (!resultCalc.value) return
  const metric = resultCalc.metric.trim() || 'Показатель'
  const sample = resultCalc.sample ? `, проверяем на ${resultCalc.sample} реальных примерах` : ''
  const text = `${metric[0].toUpperCase()}${metric.slice(1)} — ${resultCalc.dir} ${resultCalc.value} ${resultCalc.unit}${sample}.`
  form.kpi = form.kpi.trim() ? sentence(form.kpi, text) : text
  Object.assign(resultCalc, { metric: '', value: '', sample: '' })
}

function insertTerm() {
  if (!termCalc.value) return
  form.expectedResult = sentence(form.expectedResult, `Срок ${termCalc.value} ${termCalc.unit}, на выходе — ${termCalc.deliverable}.`)
  termCalc.value = ''
}

/** voice input: the recognised text is added to the end of the field */
function dictate(field: TaskField, text: string) {
  const cur = form[field].trim()
  form[field] = cur ? `${cur.replace(/[.\s]+$/, '')}. ${text}` : text
}

function pick(text: string) {
  if (form.constraints.includes(text)) return
  form.constraints = form.constraints.trim() ? `${form.constraints.trim().replace(/[.;\s]+$/, '')}; ${text}` : text
}

// ---------- load / save ----------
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
      budget: t.budget ?? null,
    })
    status.value = t.status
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
  for (const k of Object.keys(form) as (keyof Form)[]) {
    if (form[k] !== saved[k]) (diff as any)[k] = form[k]
  }
  if (!Object.keys(diff).length && taskId.value) return
  if (!taskId.value && !form.title.trim() && !form.pain.trim()) return
  saving.value = true
  try {
    const t = taskId.value ? await tasks.patch(taskId.value, diff) : await tasks.create({ ...form })
    if (!taskId.value) {
      taskId.value = t.id
      syncQuery()
    }
    status.value = t.status
    saved = { ...form }
    savedAt.value = Date.now()
  } finally {
    saving.value = false
  }
}

// drafts save themselves after a pause; published tasks save on «Далее» (every edit of a live task counts)
let autosave: ReturnType<typeof setTimeout> | null = null
watch(
  form,
  () => {
    if (!isDraft.value) return
    if (autosave) clearTimeout(autosave)
    autosave = setTimeout(() => {
      save()
        .then(() => maybeAutoAsk())
        .catch(() => undefined)
    }, 1500)
  },
  { deep: true },
)
onBeforeUnmount(() => {
  if (autosave) clearTimeout(autosave)
})

async function go(i: number) {
  if (i > reached.value || i === step.value) return
  try {
    await save()
  } catch (e) {
    toast.error(e)
    return
  }
  suggestions.value = []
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
    suggestions.value = []
    step.value++
    reached.value = Math.max(reached.value, step.value)
    syncQuery()
    window.scrollTo({ top: 0, behavior: 'smooth' })
    return
  }
  navigateTo(`/entrepreneur/tasks/${taskId.value}?check=1`)
}

function back() {
  if (step.value === 0) return navigateTo('/entrepreneur/tasks/new')
  go(step.value - 1)
}

// ---------- AI suggestions for the fields of this step ----------
type Pick = TaskRewriteSuggestion & { on: boolean }
const suggestions = ref<Pick[]>([])
const asking = ref(false)
const askedFor = ref('')

/** the text of this step — the AI is asked again only when it changed */
const stepText = computed(() => current.value.fields.map((f) => form[f]).join('|'))

async function ask(silent = false) {
  if (asking.value) return
  asking.value = true
  try {
    await save()
    if (!taskId.value) {
      if (!silent) toast.error('Сначала назовите задачу')
      return
    }
    askedFor.value = stepText.value
    const { suggestions: list } = await tasks.rewrite(taskId.value, current.value.fields)
    const own = list.filter((s) => (current.value.fields as string[]).includes(s.field) && s.suggestion.trim() !== form[s.field as TaskField]?.trim())
    suggestions.value = own.slice(0, 3).map((s) => ({ ...s, on: true }))
    if (!own.length && !silent) toast.info('AI считает, что на этом шаге всё сформулировано хорошо')
  } catch (e) {
    if (!silent) toast.error(e)
  } finally {
    asking.value = false
  }
}

/** unobtrusive: after a pause in typing, ask once for this text if the step is not clear yet */
function maybeAutoAsk() {
  if (!isDraft.value || tone.value === 'good' || tone.value === 'empty') return
  if (askedFor.value === stepText.value || stepText.value.replace(/\|/g, '').trim().length < 12) return
  ask(true)
}

const chosen = computed(() => suggestions.value.filter((s) => s.on))

function applyChosen() {
  for (const s of chosen.value) form[s.field as TaskField] = s.suggestion
  suggestions.value = suggestions.value.filter((s) => !s.on)
  askedFor.value = stepText.value
  toast.ok('Подставлено — поправьте «N» на свои цифры')
}

const hasN = computed(() => current.value.fields.some((f) => /(^|\s)N(\s|$|[.,%])/.test(form[f])))
</script>

<template>
  <div class="page">
    <header class="cmp-head">
      <div>
        <p class="eyebrow">{{ taskId ? (isDraft ? 'Черновик · сохраняется сам' : 'Правка опубликованной задачи') : 'Новая задача' }}</p>
        <h1 class="h2" style="margin: 0">Опишите задачу — AI поможет сформулировать</h1>
      </div>
      <span class="cmp-save small muted" aria-live="polite">
        <template v-if="saving"><span class="dot dot--live" /> сохраняем…</template>
        <template v-else-if="savedAt">✓ сохранено</template>
      </span>
    </header>

    <nav class="steps" aria-label="Шаги">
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
        <span class="steps__n">Шаг {{ i + 1 }} из {{ roadmapSteps.length }}</span>
        <span class="steps__label">{{ s.label }}</span>
        <UiIcon :name="i < step ? 'check' : STEP_ICONS[i]" :size="18" class="steps__icon" />
      </button>
    </nav>

    <div class="grid-side cmp">
      <Transition name="swap" mode="out-in">
        <section :key="step" class="card q">
          <h2 class="h2">{{ current.question }}</h2>
          <p class="muted" style="margin: 0 0 18px">{{ current.subtitle }}</p>

          <UiSkeleton v-if="loading" :rows="2" :height="110" />

          <!-- 1. problem -->
          <div v-else-if="current.key === 'problem'" class="stack">
            <div class="grid-2" style="gap: 12px">
              <div class="field" style="margin: 0">
                <label for="title">Название задачи</label>
                <input id="title" v-model="form.title" maxlength="300" placeholder="Например: быстрее готовить отчёты для клиентов" />
              </div>
              <div class="field" style="margin: 0">
                <label for="industry">Отрасль</label>
                <input id="industry" v-model="form.industry" maxlength="200" placeholder="Логистика, ритейл, производство…" />
              </div>
            </div>
            <div class="field" style="margin: 0">
              <div class="lbl-row">
                <label for="pain">Что происходит и чем это мешает</label>
                <UiVoiceButton @text="(t) => dictate('pain', t)" />
              </div>
              <textarea
                id="pain"
                v-model="form.pain"
                maxlength="5000"
                placeholder="Менеджеры вручную собирают отчёт из Excel и 1С — на один заказ уходит 2 дня, клиенты ждут."
              />
            </div>
          </div>

          <!-- 2. constraints -->
          <div v-else-if="current.key === 'constraints'" class="stack">
            <div class="field" style="margin: 0">
              <div class="lbl-row">
                <label for="constraints">Ограничения</label>
                <UiVoiceButton @text="(t) => dictate('constraints', t)" />
              </div>
              <textarea id="constraints" v-model="form.constraints" maxlength="5000" placeholder="Работаем в 1С и Битрикс24, данные клиентов не покидают РФ, текущие системы нельзя останавливать." />
            </div>
            <div>
              <p class="label" style="margin: 0 0 8px">Быстро добавить</p>
              <div class="chips">
                <button v-for="c in CONSTRAINT_PICKS" :key="c" type="button" class="chip" :class="{ 'is-active': form.constraints.includes(c) }" @click="pick(c)">
                  <UiIcon :name="form.constraints.includes(c) ? 'check' : 'plus'" :size="13" /> {{ c }}
                </button>
              </div>
            </div>
          </div>

          <!-- 3. result and price -->
          <div v-else class="stack">
            <div class="field" style="margin: 0">
              <div class="lbl-row">
                <label for="kpi">По какому результату вы примете работу</label>
                <UiVoiceButton @text="(t) => dictate('kpi', t)" />
              </div>
              <textarea id="kpi" v-model="form.kpi" maxlength="2000" placeholder="Отчёт по заказу готов за 1 час вместо 2 дней — проверяем на 20 реальных заказах." />
            </div>
            <div class="grid-2" style="gap: 12px; align-items: start">
              <div class="field" style="margin: 0">
                <div class="lbl-row">
                  <label for="terms">Срок и что получите на выходе</label>
                  <UiVoiceButton @text="(t) => dictate('expectedResult', t)" />
                </div>
                <textarea id="terms" v-model="form.expectedResult" class="q__short" maxlength="5000" placeholder="3 недели, на выходе — работающий сервис и инструкция." />
              </div>
              <div class="field" style="margin: 0">
                <label for="budget">Бюджет</label>
                <div class="money">
                  <input id="budget" v-model="budgetText" inputmode="numeric" placeholder="150 000" autocomplete="off" />
                  <span>₽</span>
                </div>
                <p class="small muted" style="margin: 6px 0 0">{{ form.budget ? 'Исполнители увидят эту сумму в заказе.' : 'Пусто — «по договорённости».' }}</p>
              </div>
            </div>
          </div>
        </section>
      </Transition>

      <!-- AI panel: its colour follows how clear the step is -->
      <aside class="card tile ai" :class="`ai--${tone}`" aria-live="polite">
        <div class="ai__head">
          <span class="ai__diamond" />
          <p class="eyebrow" style="margin: 0">AI-помощник</p>
        </div>

        <Transition name="fade" mode="out-in">
          <div :key="tone + step">
            <h3 class="ai__title">{{ toneText.title || current.aiTitle }}</h3>
            <p class="ai__body">{{ toneText.body || current.aiBody }}</p>
          </div>
        </Transition>

        <!-- form-like hints: fill a number, insert a ready sentence -->
        <form v-if="needPainNumber" class="ai__form" @submit.prevent="insertPain">
          <p class="ai__form-title">Сколько это стоит сейчас?</p>
          <div class="ai__row">
            <input v-model="painCalc.amount" inputmode="numeric" placeholder="12" aria-label="Число" class="ai__num" />
            <select v-model="painCalc.unit" aria-label="Единица">
              <option v-for="u in PAIN_UNITS" :key="u">{{ u }}</option>
            </select>
          </div>
          <button type="submit" class="btn btn--sm ai__put" :disabled="!painCalc.amount">Подставить в текст</button>
        </form>

        <form v-if="needResultNumber" class="ai__form" @submit.prevent="insertResult">
          <p class="ai__form-title">Результат в цифрах</p>
          <input v-model="resultCalc.metric" placeholder="Что измеряем: время отчёта, доля ошибок…" aria-label="Показатель" />
          <div class="ai__row">
            <select v-model="resultCalc.dir" aria-label="Направление">
              <option>не меньше</option>
              <option>не больше</option>
            </select>
            <input v-model="resultCalc.value" inputmode="decimal" placeholder="80" aria-label="Значение" class="ai__num" />
            <select v-model="resultCalc.unit" aria-label="Единица">
              <option v-for="u in RESULT_UNITS" :key="u">{{ u }}</option>
            </select>
          </div>
          <label class="ai__row ai__inline">
            Проверим на
            <input v-model="resultCalc.sample" inputmode="numeric" placeholder="20" aria-label="Число примеров" class="ai__num" />
            примерах
          </label>
          <button type="submit" class="btn btn--sm ai__put" :disabled="!resultCalc.value">Подставить в текст</button>
        </form>

        <form v-if="needTerm && !needResultNumber" class="ai__form" @submit.prevent="insertTerm">
          <p class="ai__form-title">Срок и результат на выходе</p>
          <div class="ai__row">
            <input v-model="termCalc.value" inputmode="numeric" placeholder="3" aria-label="Срок" class="ai__num" />
            <select v-model="termCalc.unit" aria-label="Единица срока">
              <option v-for="u in DEADLINE_UNITS" :key="u">{{ u }}</option>
            </select>
          </div>
          <select v-model="termCalc.deliverable" aria-label="Что получите">
            <option v-for="d in DELIVERABLES" :key="d">{{ d }}</option>
          </select>
          <button type="submit" class="btn btn--sm ai__put" :disabled="!termCalc.value">Подставить в текст</button>
        </form>

        <!-- AI rewrite suggestions -->
        <Transition name="fade">
          <div v-if="suggestions.length" class="ai__sugg">
            <p class="ai__form-title">AI предлагает формулировку</p>
            <label v-for="s in suggestions" :key="s.field + s.suggestion" class="ai__opt">
              <input v-model="s.on" type="checkbox" />
              <span>
                <b>{{ FIELD_LABEL[s.field as TaskField] || s.field }}</b>
                {{ s.suggestion }}
                <small>{{ s.reason }}</small>
              </span>
            </label>
          </div>
        </Transition>
        <p v-if="hasN" class="ai__note">Замените «N» на свои цифры — AI их не придумывает.</p>

        <div class="ai__actions">
          <button v-if="suggestions.length" type="button" class="btn btn--sm ai__put" :disabled="!chosen.length" @click="applyChosen">
            Подставить{{ chosen.length > 1 ? ` (${chosen.length})` : '' }}
          </button>
          <button type="button" class="btn btn--light btn--sm" :class="{ 'is-loading': asking }" @click="ask()">
            {{ suggestions.length ? 'Другой вариант' : 'Улучшить с AI' }}
          </button>
        </div>
      </aside>
    </div>

    <div class="row row--between cmp-nav">
      <button type="button" class="btn btn--grey" @click="back">← Назад</button>
      <button type="button" class="btn" :class="{ 'is-loading': saving }" @click="next">
        {{ step === roadmapSteps.length - 1 ? 'Проверить задачу' : 'Далее' }} <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.cmp-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 10px;
  padding: 6px 4px 0;
}

.steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.steps__item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  min-height: 62px;
  padding: 10px 44px 10px 14px;
  border: 0;
  border-radius: 14px;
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
  right: 14px;
  top: 50%;
  transform: translateY(-50%);
}

.cmp {
  grid-template-columns: minmax(0, 1fr) minmax(300px, 380px);
  align-items: start;
}

@media (max-width: 760px) {
  .cmp {
    grid-template-columns: minmax(0, 1fr);
  }
}

.q {
  min-height: 380px;
}

.q textarea {
  min-height: 140px;
}

.q textarea.q__short {
  min-height: 96px;
}

.lbl-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}

.lbl-row label {
  margin: 0 !important;
  color: var(--muted);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.money {
  position: relative;
}

.money input {
  width: 100%;
  padding-right: 40px !important;
  font-size: 18px;
  font-weight: 700;
}

.money span {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--muted);
  font-weight: 700;
}

/* ---------- AI panel ---------- */
.ai {
  position: sticky;
  top: 96px;
  justify-content: flex-start;
  gap: 14px;
  background: var(--dark);
  color: var(--on-dark);
  transition:
    background-color 0.6s var(--ease),
    color 0.4s;
}

.ai--weak {
  background: #fbefd8;
  color: #4a2f05;
}

.ai--ok {
  background: var(--dark);
}

.ai--good {
  background: var(--accent);
  color: #fff;
}

.ai__head {
  display: flex;
  align-items: center;
  gap: 12px;
}

.ai .eyebrow {
  color: inherit;
  opacity: 0.75;
}

.ai__diamond {
  width: 18px;
  height: 18px;
  margin: 4px;
  border: 2.5px solid currentColor;
  border-radius: 3px;
  transform: rotate(45deg);
  animation: spin-diamond 6s var(--ease) infinite;
}

.ai__title {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 22px;
  font-weight: 500;
  line-height: 1.1;
  letter-spacing: -0.04em;
}

.ai__body {
  margin: 0;
  font-size: 14px;
  opacity: 0.85;
}

.ai__form,
.ai__sugg {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.1);
}

.ai--weak .ai__form,
.ai--weak .ai__sugg {
  background: rgba(255, 255, 255, 0.7);
}

.ai__form-title {
  margin: 0;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.ai__form input,
.ai__form select {
  min-width: 0;
  min-height: 36px;
  padding: 6px 10px;
  border: 0;
  border-radius: 10px;
  background: #fff;
  color: var(--ink);
  font-size: 14px;
}

.ai__row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.ai__row select {
  flex: 1;
}

.ai__num {
  width: 72px;
  flex: none;
}

.ai__inline {
  flex-wrap: nowrap;
  font-size: 13px;
}

.ai__put {
  align-self: flex-start;
}

.ai__opt {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  font-size: 14px;
  line-height: 1.4;
  cursor: pointer;
}

.ai__opt input {
  margin-top: 3px;
  accent-color: var(--accent);
}

.ai__opt b {
  display: block;
  font-size: 11px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  opacity: 0.8;
}

.ai__opt small {
  display: block;
  margin-top: 4px;
  opacity: 0.7;
}

.ai__note {
  margin: 0;
  font-size: 12px;
  font-weight: 700;
}

.ai__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 4px;
}

.ai--good .ai__put {
  background: #fff;
  color: var(--accent);
}

@media (max-width: 760px) {
  .steps__item {
    min-height: 54px;
    padding: 8px 10px;
  }
  .steps__label {
    font-size: 13px;
  }
  .steps__icon {
    display: none;
  }
  .ai {
    position: static;
  }
  .cmp-nav {
    position: sticky;
    bottom: 0;
    z-index: 5;
    margin: 0 calc(var(--gutter) * -1);
    padding: 10px var(--gutter);
    background: linear-gradient(transparent, var(--bg) 30%);
  }
}
</style>
