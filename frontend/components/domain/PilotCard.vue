<script setup lang="ts">
import type { DemoReviewResponse, Key, Pilot, PilotWeeklyResponse } from '~/types/models'

/** Pilot block from the Figma file: header, stage bar, KPI tile, AI feed, action bar. */
const props = defineProps<{ pilot: Pilot; title: string; role: 'entrepreneur' | 'developer'; counterpart?: string }>()
const emit = defineEmits<{ key: [key: Key] }>()

const pilots = usePilotsStore()
const toast = useToast()

const busy = ref('')
const weekly = ref<PilotWeeklyResponse | null>(null)
const demoText = ref('')
const demo = ref<DemoReviewResponse | null>(null)
const showDemo = ref(false)

const STAGES = ['Данные', 'Модель', 'Пилот', 'Результат']
const stage = computed(() => ({ active: 3, awaiting_confirm: 3, confirmed: 4, failed: 3 })[props.pilot.status])
const progress = computed(() => ({ active: 62, awaiting_confirm: 86, confirmed: 100, failed: 62 })[props.pilot.status])
const code = computed(() => `P—${props.pilot.id.replace(/\D/g, '').slice(-3) || props.pilot.id.slice(-3).toUpperCase()}`)
/** the most visible number of the KPI: «accuracy ≥ 80%…» → 80% */
const kpiNumber = computed(() => props.pilot.kpi.match(/[−-]?\d+(?:[.,]\d+)?\s*%?/)?.[0]?.replace(/\s+/g, '') || 'KPI')
const closed = computed(() => props.pilot.status === 'confirmed' || props.pilot.status === 'failed')

async function run<T>(name: string, fn: () => Promise<T>) {
  busy.value = name
  try {
    return await fn()
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = ''
  }
}

async function confirm() {
  const res = await run('confirm', () => pilots.confirm(props.pilot.id))
  if (!res) return
  if (res.key) {
    toast.ok(`KPI подтверждён. Разработчик получил ключ на «${res.key.painLabel}» на ${res.key.daysLeft} дн.`)
    emit('key', res.key)
  } else toast.ok('KPI подтверждён. Ключ не выдан: у разработчика уже есть ключ на эту боль или KPI без числа.')
}

async function fail() {
  if (await run('fail', () => pilots.fail(props.pilot.id))) toast.info('Пилот закрыт без подтверждения')
}

async function submit() {
  if (await run('submit', () => pilots.submit(props.pilot.id))) toast.ok('Результат отправлен заказчику')
}

async function loadWeekly() {
  weekly.value = (await run('weekly', () => pilots.weekly(props.pilot.id))) || null
}

async function checkDemo() {
  if (demoText.value.trim().length < 20) {
    toast.error('Опишите результат подробнее: что сделано, на каких данных, какие цифры')
    return
  }
  demo.value =
    (await run('demo', () =>
      props.role === 'developer'
        ? pilots.demoPreflight(props.pilot.taskId, demoText.value)
        : pilots.demoReview(props.pilot.id, demoText.value),
    )) || null
}
</script>

<template>
  <article class="pc stack">
    <section class="card card--hero">
      <div class="card__top">
        <p class="eyebrow">Пилот / {{ code }} · {{ PILOT_STATUS[pilot.status] }}</p>
        <span class="card__icon"><UiIcon :name="pilot.status === 'confirmed' ? 'check' : 'bolt'" :size="22" /></span>
      </div>
      <h2 class="display display--md">
        {{ pilot.status === 'confirmed' ? 'Результат подтверждён.' : pilot.status === 'failed' ? 'Пилот не подтверждён.' : 'Пилот в работе.' }}
      </h2>
      <p class="caps" style="margin: 14px 0 0; font-size: 14px">
        {{ pilot.status === 'confirmed' ? 'Успешно' : `Этап 0${stage} / 04` }}<template v-if="counterpart"> · {{ counterpart }}</template>
      </p>
    </section>

    <div class="grid-side">
      <section class="card">
        <p class="caps text-accent" style="margin: 0 0 10px">{{ progress }}%</p>
        <h3 class="h2">{{ title }}</h3>
        <div class="bar" style="margin: 18px 0 10px"><span :style="{ width: `${progress}%` }" /></div>
        <div class="pc__stages">
          <span v-for="(s, i) in STAGES" :key="s" class="caps" :class="{ 'text-accent': i < stage }">{{ String(i + 1).padStart(2, '0') }} {{ s }}</span>
        </div>
      </section>
      <section class="card card--dark tile">
        <div class="card__top">
          <p class="eyebrow">Ключевой KPI</p>
          <UiIcon name="target" />
        </div>
        <span class="big-num" style="font-size: clamp(44px, 5vw, 68px)">{{ kpiNumber }}</span>
        <p style="margin: 0; color: #d7d7da">{{ pilot.kpi }}</p>
      </section>
    </div>

    <section class="card">
      <div class="row row--between" style="margin-bottom: 12px">
        <p class="eyebrow" style="margin: 0">AI / Ход пилота</p>
        <button v-if="role === 'entrepreneur'" type="button" class="btn btn--grey btn--sm" :class="{ 'is-loading': busy === 'weekly' }" @click="loadWeekly">Сводка недели</button>
      </div>
      <Transition name="fade" mode="out-in">
        <div v-if="weekly" key="w" class="stack">
          <div class="inset">
            <p class="caps text-accent" style="margin: 0 0 4px; font-size: 10px">Сводка AI</p>
            <p style="margin: 0; font-weight: 600">{{ weekly.summary }}</p>
          </div>
          <div v-for="q in weekly.askNext" :key="q" class="inset">
            <p class="caps text-accent" style="margin: 0 0 4px; font-size: 10px">Спросить дальше</p>
            <p style="margin: 0">{{ q }}</p>
          </div>
        </div>
        <p v-else key="e" class="muted small" style="margin: 0">
          {{ role === 'entrepreneur' ? 'AI соберёт, что сделано за неделю и о чём стоит спросить исполнителя.' : 'Проверьте демо с AI до отправки — так меньше шансов, что заказчик не подтвердит KPI.' }}
        </p>
      </Transition>

      <div v-if="!closed" style="margin-top: 16px">
        <button type="button" class="link small" style="background: none; border: 0; padding: 0; cursor: pointer" @click="showDemo = !showDemo">
          {{ role === 'developer' ? 'Проверить демо до отправки →' : 'Разобрать демо исполнителя →' }}
        </button>
        <Transition name="fade">
          <div v-if="showDemo" style="margin-top: 12px">
            <div class="field">
              <textarea v-model="demoText" placeholder="Что сделано, на каких данных, какие получились цифры…" />
            </div>
            <button type="button" class="btn btn--dark btn--sm" :class="{ 'is-loading': busy === 'demo' }" @click="checkDemo">Проверить с AI</button>
            <div v-if="demo" class="grid-side" style="margin-top: 14px">
              <div class="inset">
                <p style="margin: 0 0 8px; font-weight: 600">{{ demo.summary }}</p>
                <ul v-if="demo.gaps.length" class="bullets small">
                  <li v-for="g in demo.gaps" :key="g">{{ g }}</li>
                </ul>
              </div>
              <div class="card card--blue tile" style="padding: 18px">
                <span class="big-num" style="font-size: 48px"><UiCountUp :value="Math.round(demo.coveragePercent)" />%</span>
                <span class="caps">покрытие KPI</span>
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </section>

    <!-- actions -->
    <template v-if="role === 'entrepreneur'">
      <div v-if="pilot.status === 'awaiting_confirm'" class="pc__actions">
        <button type="button" class="cta-bar" :class="{ 'is-loading': busy === 'confirm' }" @click="confirm">
          <span>Подтвердить результат</span>
          <span class="cta-bar__mid">Разработчик получит ключ</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
        <button type="button" class="btn btn--danger" :class="{ 'is-loading': busy === 'fail' }" @click="fail">KPI не достигнут</button>
      </div>
      <div v-else-if="pilot.status === 'active'" class="card card--grey row row--between">
        <p style="margin: 0">Исполнитель работает. Подтвердить можно после того, как он отправит результат.</p>
        <button type="button" class="btn btn--danger btn--sm" :class="{ 'is-loading': busy === 'fail' }" @click="fail">Остановить пилот</button>
      </div>
    </template>
    <template v-else>
      <button v-if="pilot.status === 'active'" type="button" class="cta-bar" :class="{ 'is-loading': busy === 'submit' }" @click="submit">
        <span>Отправить результат</span>
        <span class="cta-bar__mid">Заказчик проверит KPI</span>
        <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
      </button>
      <div v-else-if="pilot.status === 'awaiting_confirm'" class="card card--ice row" style="gap: 12px">
        <span class="dot dot--live text-accent" /> Ждём, пока заказчик подтвердит KPI.
      </div>
      <NuxtLink v-else-if="pilot.status === 'confirmed'" to="/developer/keys" class="cta-bar">
        <span>Ваш ключ</span>
        <span class="cta-bar__mid">14 дней владения</span>
        <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
      </NuxtLink>
    </template>
  </article>
</template>

<style scoped>
.pc__stages {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
}

.pc__actions {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  align-items: stretch;
}

@media (max-width: 640px) {
  .pc__actions {
    grid-template-columns: 1fr;
  }
}
</style>
