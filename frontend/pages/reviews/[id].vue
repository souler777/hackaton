<script setup lang="ts">
import type { CodeReview } from '~/types/models'

/**
 * Full code review report in plain words: what the project is, what each score means and why,
 * what is good, what is wrong and how to fix it, how ready it is to run, how much work is left.
 * Profile reviews are public; a review of a work result is shown only to the two participants.
 */
const route = useRoute()
const auth = useAuthStore()
const toast = useToast()

setPageLayout(auth.role === 'entrepreneur' && auth.onboardingDone ? 'entrepreneur' : auth.role === 'developer' && auth.onboardingDone ? 'developer' : 'default')

const id = computed(() => String(route.params.id))
const review = ref<CodeReview | null>(null)
const loading = ref(true)
const failed = ref('')
let timer: ReturnType<typeof setTimeout> | null = null

useHead({ title: () => `Отчёт AI: ${review.value?.name || 'проект'} — Ключ` })

async function load() {
  try {
    review.value = await api<CodeReview>(`/code-reviews/${id.value}`, { auth: auth.isAuthenticated })
    if (!['done', 'failed'].includes(review.value.status)) timer = setTimeout(load, 4000)
  } catch (e) {
    failed.value = errorText(e)
  } finally {
    loading.value = false
  }
}
onMounted(load)
onBeforeUnmount(() => timer && clearTimeout(timer))

const r = computed(() => review.value?.report || null)
const scores = computed(() => r.value?.scores)
const findings = computed(() => r.value?.findings || [])
const groups = computed(() =>
  (['critical', 'major', 'minor'] as const)
    .map((sev) => ({ sev, items: findings.value.filter((f) => f.severity === sev) }))
    .filter((g) => g.items.length),
)
const ready = computed(() => r.value?.productionReadiness || [])
const readyShare = computed(() => (ready.value.length ? Math.round((ready.value.filter((x) => x.ok).length / ready.value.length) * 100) : 0))
const recs = computed(() => (r.value?.recommendations || []).map((x) => String(x)))
const flags = computed(() => (r.value?.authenticity as { flags?: string[] } | undefined)?.flags || [])

const SEV = {
  critical: { title: 'Критичные', note: 'Исправить до запуска: риск потери данных, взлома или падения.', tone: 'pill--danger' },
  major: { title: 'Серьёзные', note: 'Стоит исправить в ближайшее время.', tone: 'pill--warn' },
  minor: { title: 'Мелкие', note: 'Шероховатости, на работу почти не влияют.', tone: '' },
} as const

const LEVEL_TEXT: Record<string, string> = {
  junior: 'Начальный уровень: проект работает, но требует заметной доработки перед серьёзным использованием.',
  middle: 'Средний уровень: крепкая работа, есть что улучшить.',
  senior: 'Сильный уровень: аккуратный проект, близкий к промышленному качеству.',
}
const CONFIDENCE: Record<string, string> = {
  high: 'Высокая точность: AI прочитал ключевые файлы, находки перепроверены второй моделью.',
  medium: 'Средняя точность: часть проверок выполнена без AI или проект небольшой.',
  low: 'Низкая точность: кода мало, выводы предварительные.',
}

function tone(score: number) {
  return score >= 80 ? 'is-good' : score >= 60 ? 'is-ok' : score >= 40 ? 'is-weak' : 'is-bad'
}
function word(score: number) {
  return score >= 80 ? 'хорошо' : score >= 60 ? 'нормально' : score >= 40 ? 'слабо' : 'плохо'
}

const back = computed(() => {
  if (review.value?.purpose === 'deliverable') return { to: auth.role === 'developer' ? '/developer/pilots' : '/entrepreneur/pilots', label: 'К работе' }
  if (review.value) return { to: `/developers/${review.value.developerId}`, label: 'К профилю исполнителя' }
  return { to: '/', label: 'На главную' }
})

function copyLink() {
  navigator.clipboard?.writeText(location.href).then(() => toast.ok('Ссылка скопирована'))
}
</script>

<template>
  <div :class="{ container: !auth.isAuthenticated }">
    <header v-if="!auth.isAuthenticated" class="row row--between" style="padding: 20px 0">
      <UiLogo />
      <NuxtLink to="/auth/register" class="btn btn--sm">Регистрация</NuxtLink>
    </header>

    <div class="page rv">
      <UiSkeleton v-if="loading" :rows="4" :height="140" />
      <UiEmpty v-else-if="failed || !review" title="Отчёт не найден" :text="failed || 'Возможно, он закрыт для вас.'" icon="doc" />

      <template v-else>
        <NuxtLink :to="back.to" class="link small">← {{ back.label }}</NuxtLink>

        <!-- header -->
        <div class="grid-side grid-side--narrow">
          <section class="card card--hero">
            <div class="card__top">
              <p class="eyebrow">{{ review.purpose === 'deliverable' ? 'AI-разбор результата работы' : 'AI-проверка проекта' }}</p>
              <button v-if="review.purpose !== 'deliverable'" type="button" class="btn btn--grey btn--sm" @click="copyLink">Скопировать ссылку</button>
            </div>
            <h1 class="display display--md" style="overflow-wrap: anywhere">{{ review.name }}</h1>
            <p v-if="r?.summary?.purpose" class="lead">{{ r.summary.purpose }}</p>
            <a v-if="review.repoUrl" :href="review.repoUrl" target="_blank" rel="noopener noreferrer" class="link small">{{ review.repoUrl }}</a>
          </section>
          <section class="card tile" :class="review.status === 'done' ? 'card--blue' : 'card--dark'">
            <template v-if="review.status === 'done' && scores">
              <p class="eyebrow">Итоговая оценка</p>
              <span class="big-num"><UiCountUp :value="scores.overall" /></span>
              <p class="small" style="margin: -6px 0 0; opacity: 0.85">из 100</p>
              <p class="caps" style="margin: 0">{{ LEVEL[scores.level] || scores.level }}</p>
            </template>
            <template v-else-if="review.status === 'failed'">
              <p class="eyebrow">Проверка не удалась</p>
              <p style="margin: 0">{{ review.error || 'Попробуйте ещё раз.' }}</p>
            </template>
            <template v-else>
              <p class="eyebrow">Идёт проверка · {{ review.progress }}%</p>
              <p style="margin: 0">{{ review.stage }}</p>
              <div class="bar" style="margin-top: 12px"><span :style="{ width: `${review.progress}%` }" /></div>
            </template>
          </section>
        </div>

        <template v-if="review.status === 'done' && r">
          <!-- plain summary -->
          <section class="card card--ice">
            <p class="eyebrow eyebrow--accent">Коротко — простыми словами</p>
            <p class="rv__lead">{{ r.summary?.businessSummary || r.summary?.overview }}</p>
            <p v-if="scores" class="small" style="margin: 10px 0 0">
              {{ LEVEL_TEXT[scores.level] }} {{ CONFIDENCE[scores.confidence] }}
            </p>
          </section>

          <!-- does the result close the task (work results only) -->
          <section v-if="r.taskFit" class="card">
            <div class="row row--between">
              <div>
                <p class="eyebrow eyebrow--accent" style="margin: 0 0 4px">Соответствие задаче заказчика</p>
                <h2 class="h3" style="margin: 0">{{ r.taskFit.summary }}</h2>
              </div>
              <span class="rv__fit" :class="tone(r.taskFit.coveragePercent)">{{ Math.round(r.taskFit.coveragePercent) }}%</span>
            </div>
            <div class="grid-2" style="margin-top: 12px">
              <div v-if="r.taskFit.strengths?.length">
                <p class="label">Что закрыто</p>
                <ul class="ticks small"><li v-for="x in r.taskFit.strengths" :key="x">{{ x }}</li></ul>
              </div>
              <div v-if="r.taskFit.gaps?.length">
                <p class="label">Чего не хватает</p>
                <ul class="bullets small"><li v-for="x in r.taskFit.gaps" :key="x">{{ x }}</li></ul>
              </div>
            </div>
          </section>

          <!-- passport -->
          <section class="card">
            <p class="eyebrow">Паспорт проекта</p>
            <div class="rv__facts">
              <div v-if="r.passport?.linesOfCode != null"><b>{{ r.passport.linesOfCode.toLocaleString('ru-RU') }}</b><span>строк кода</span></div>
              <div v-if="r.passport?.files != null"><b>{{ r.passport.files }}</b><span>файлов</span></div>
              <div v-if="(r.passport as any)?.testLines != null"><b>{{ ((r.passport as any).testLines as number).toLocaleString('ru-RU') }}</b><span>строк тестов</span></div>
              <div v-if="r.techDebtHours != null"><b>≈ {{ r.techDebtHours }} ч</b><span>на исправление замечаний</span></div>
            </div>
            <div class="chips" style="margin-top: 12px">
              <span v-for="l in r.passport?.languages || []" :key="l.name" class="chip">{{ l.name }}<template v-if="l.share"> · {{ Math.round((l.share as number) * 100) }}%</template></span>
              <span v-for="fw in r.passport?.frameworks || []" :key="fw" class="chip is-active">{{ fw }}</span>
            </div>
            <p v-if="(r.summary?.architecture as any)?.notes" class="small" style="margin: 12px 0 0">
              <b>Устройство:</b> {{ (r.summary?.architecture as any).style }} — {{ (r.summary?.architecture as any).notes }}
            </p>
          </section>

          <!-- scores explained -->
          <section v-if="scores" class="card">
            <p class="eyebrow">Оценки по разделам — что они значат</p>
            <div class="rv__dims">
              <article v-for="d in scores.dimensions" :key="d.key" class="rv__dim" :class="tone(d.score)">
                <div class="rv__dim-head">
                  <h3 class="h3" style="margin: 0">{{ d.title }}</h3>
                  <span class="rv__score">{{ d.score }}<small>/100</small></span>
                </div>
                <div class="bar"><span :style="{ width: `${d.score}%` }" /></div>
                <p class="rv__verdict">{{ d.verdict || word(d.score) }}</p>
                <ul v-if="d.explain?.length" class="rv__why">
                  <li v-for="(x, i) in d.explain" :key="x" :class="{ 'is-meaning': i === 0 }">{{ x }}</li>
                </ul>
              </article>
            </div>
          </section>

          <!-- strengths -->
          <section v-if="r.strengths?.length" class="card">
            <p class="eyebrow eyebrow--accent">Что сделано хорошо</p>
            <ul class="ticks">
              <li v-for="x in r.strengths" :key="x.text">{{ x.text }}</li>
            </ul>
          </section>

          <!-- findings -->
          <section class="card">
            <p class="eyebrow">Проблемы и как их исправить · {{ findings.length }}</p>
            <p v-if="!findings.length" class="muted" style="margin: 0">Серьёзных проблем AI не нашёл.</p>
            <div v-for="g in groups" :key="g.sev" class="rv__group">
              <div class="row" style="gap: 10px; margin-bottom: 8px">
                <span class="pill" :class="SEV[g.sev].tone">{{ SEV[g.sev].title }} · {{ g.items.length }}</span>
                <span class="small muted">{{ SEV[g.sev].note }}</span>
              </div>
              <details v-for="(f, i) in g.items" :key="i" class="rv__finding" :open="g.sev === 'critical'">
                <summary>
                  <span>{{ f.title }}</span>
                  <code v-if="f.file">{{ f.file }}<template v-if="f.line">:{{ f.line }}</template></code>
                </summary>
                <p v-if="f.why"><b>Почему это важно:</b> {{ f.why }}</p>
                <p v-if="f.fix"><b>Как исправить:</b> {{ f.fix }}</p>
                <p v-if="f.effortHours" class="small muted">Примерно {{ f.effortHours }} ч работы</p>
              </details>
            </div>
          </section>

          <!-- readiness -->
          <section v-if="ready.length" class="card">
            <div class="row row--between">
              <p class="eyebrow" style="margin: 0">Готовность к запуску</p>
              <span class="pill" :class="readyShare >= 70 ? 'pill--ok' : readyShare >= 40 ? 'pill--warn' : 'pill--danger'">{{ readyShare }}% пунктов</span>
            </div>
            <ul class="rv__ready">
              <li v-for="x in ready" :key="x.item" :class="{ ok: x.ok }">
                <UiIcon :name="x.ok ? 'check' : 'close'" :size="15" /> {{ x.item }}
              </li>
            </ul>
          </section>

          <!-- next steps -->
          <section v-if="recs.length" class="card card--dark">
            <p class="eyebrow">Что сделать дальше</p>
            <ol class="rv__recs">
              <li v-for="x in recs" :key="x">{{ x }}</li>
            </ol>
          </section>

          <section v-if="flags.length" class="card card--grey">
            <p class="eyebrow">На что обратить внимание</p>
            <ul class="bullets small"><li v-for="x in flags" :key="x">{{ x }}</li></ul>
          </section>
        </template>
      </template>
    </div>
  </div>
</template>

<style scoped>
.rv__lead {
  margin: 0;
  font-size: clamp(16px, 1.5vw, 19px);
  line-height: 1.5;
}

.rv__facts {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 10px;
}

.rv__facts div {
  display: flex;
  flex-direction: column;
  padding: 12px 14px;
  border-radius: 14px;
  background: var(--surface-2);
}

.rv__facts b {
  font-family: var(--font-display);
  font-size: 22px;
  letter-spacing: -0.04em;
}

.rv__facts span {
  color: var(--muted);
  font-size: 12px;
}

.rv__dims {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
  gap: 10px;
}

.rv__dim {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: 18px;
}

.rv__dim-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 2px 8px;
}

.rv__dim-head .h3 {
  min-width: 0;
  overflow-wrap: anywhere;
}

.rv__score {
  font-family: var(--font-display);
  font-size: 26px;
  font-weight: 600;
  letter-spacing: -0.05em;
}

.rv__score small {
  color: var(--muted);
  font-size: 12px;
}

.rv__verdict {
  margin: 0;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.is-good .rv__verdict,
.is-good .rv__score {
  color: var(--ok);
}

.is-ok .rv__verdict,
.is-ok .rv__score {
  color: var(--accent);
}

.is-weak .rv__verdict,
.is-weak .rv__score {
  color: var(--warn);
}

.is-bad .rv__verdict,
.is-bad .rv__score {
  color: var(--danger);
}

.is-weak .bar > span {
  background: var(--warn);
}

.is-bad .bar > span {
  background: var(--danger);
}

.rv__why {
  margin: 0;
  padding-left: 18px;
  font-size: 13px;
  line-height: 1.45;
}

.rv__why li.is-meaning {
  margin-left: -18px;
  list-style: none;
  color: var(--muted);
}

.rv__fit {
  font-family: var(--font-display);
  font-size: 44px;
  font-weight: 600;
  letter-spacing: -0.05em;
}

.rv__fit.is-good {
  color: var(--ok);
}

.rv__fit.is-ok {
  color: var(--accent);
}

.rv__fit.is-weak,
.rv__fit.is-bad {
  color: var(--warn);
}

.rv__group + .rv__group {
  margin-top: 18px;
}

.rv__finding {
  margin-bottom: 6px;
  padding: 10px 14px;
  border-radius: 12px;
  background: var(--surface-2);
}

.rv__finding summary {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 6px 12px;
  font-weight: 700;
  cursor: pointer;
}

.rv__finding code {
  color: var(--muted);
  font-size: 12px;
  font-weight: 500;
  overflow-wrap: anywhere;
}

.rv__finding p {
  margin: 8px 0 0;
  font-size: 14px;
  line-height: 1.45;
}

.rv__ready {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 6px 14px;
  margin: 12px 0 0;
  padding: 0;
  list-style: none;
}

.rv__ready li {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--danger);
  font-size: 14px;
}

.rv__ready li.ok {
  color: var(--ink);
}

.rv__ready li.ok :deep(svg) {
  color: var(--ok);
}

.rv__recs {
  margin: 0;
  padding-left: 20px;
  color: #e5e5e7;
  line-height: 1.5;
}

.rv__recs li + li {
  margin-top: 6px;
}
</style>
