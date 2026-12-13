<script setup lang="ts">
import type { DemoReviewResponse, Key, Pilot, PilotWeeklyResponse } from '~/types/models'

/** One piece of work (a pilot in the API): header, stage bar, target tile, AI feed, actions, link to the chat. */
const props = defineProps<{ pilot: Pilot; title: string; role: 'entrepreneur' | 'developer'; counterpart?: string }>()
const emit = defineEmits<{ key: [key: Key] }>()

const pilots = usePilotsStore()
const chats = useChatsStore()
const toast = useToast()
const chat = computed(() => chats.items.find((c) => c.pilotId === props.pilot.id || (c.taskId === props.pilot.taskId && c.developer.id === props.pilot.developerId)))

const busy = ref('')
const weekly = ref<PilotWeeklyResponse | null>(null)
const demoText = ref('')
const demo = ref<DemoReviewResponse | null>(null)
const showDemo = ref(false)

const results = ref(0)
const STAGES = ['Договорились', 'Работа и сдача файлов', 'Проверка заказчиком', 'Принято']
const stage = computed(() => ({ active: 2, awaiting_confirm: 3, confirmed: 4, failed: 3 })[props.pilot.status])
const progress = computed(() => ({ active: results.value ? 50 : 35, awaiting_confirm: 80, confirmed: 100, failed: 80 })[props.pilot.status])

/** one plain sentence: what this side should do right now */
const next = computed(() => {
  const st = props.pilot.status
  if (props.role === 'developer') {
    if (st === 'active') return results.value ? 'Когда всё сдано — нажмите «Отправить на проверку» внизу.' : 'Сдайте результат: добавьте файлы или ссылку на репозиторий.'
    if (st === 'awaiting_confirm') return 'Заказчик проверяет результат. Можно добавить файлы, если он попросит.'
    if (st === 'confirmed') return 'Результат принят — вы получили ключ на такие задачи.'
    return 'Заказчик не принял результат. Обсудите в чате, что пошло не так.'
  }
  if (st === 'active') return results.value ? 'Исполнитель присылает файлы — можно посмотреть их и разобрать с AI.' : 'Исполнитель работает. Файлы результата появятся ниже и в чате.'
  if (st === 'awaiting_confirm') return 'Проверьте результат: скачайте файлы, нажмите «Разбор AI», затем примите или отклоните.'
  if (st === 'confirmed') return 'Вы приняли результат.'
  return 'Вы не приняли результат — задача снова открыта для исполнителей.'
})
/** the most visible number of the target: «accuracy ≥ 80%…» → 80% */
const kpiNumber = computed(() => props.pilot.kpi.match(/[−-]?\d+(?:[.,]\d+)?\s*%?/)?.[0]?.replace(/\s+/g, '') || 'Цель')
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
    toast.ok(`Результат принят. Исполнитель получил ключ на «${res.key.painLabel}» на ${res.key.daysLeft} дн.`)
    emit('key', res.key)
  } else toast.ok('Результат принят. Ключ не выдан: у исполнителя уже есть ключ на такую задачу или в цели нет цифры.')
}

async function fail() {
  if (await run('fail', () => pilots.fail(props.pilot.id))) toast.info('Работа закрыта без подтверждения')
}

async function submit() {
  if (!results.value) {
    toast.error('Сначала добавьте результат — файл или ссылку на репозиторий')
    return
  }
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
        <p class="eyebrow">Работа · {{ PILOT_STATUS[pilot.status] }}</p>
        <span class="card__icon"><UiIcon :name="pilot.status === 'confirmed' ? 'check' : 'bolt'" :size="22" /></span>
      </div>
      <h2 class="display display--md">
        {{ pilot.status === 'confirmed' ? 'Результат принят.' : pilot.status === 'failed' ? 'Результат не принят.' : pilot.status === 'awaiting_confirm' ? 'Ждёт проверки.' : 'Идёт работа.' }}
      </h2>
      <div class="row" style="margin-top: 14px">
        <p class="caps" style="margin: 0; font-size: 14px">
          {{ pilot.status === 'confirmed' ? 'Успешно' : `Этап ${stage} из 4` }}<template v-if="counterpart"> · {{ counterpart }}</template>
        </p>
        <NuxtLink v-if="chat" :to="{ path: role === 'entrepreneur' ? '/entrepreneur/chats' : '/developer/chats', query: { id: chat.id } }" class="btn btn--grey btn--sm">
          <UiIcon name="chat" :size="14" /> Переписка<template v-if="chat.unreadCount"> · {{ chat.unreadCount }}</template>
        </NuxtLink>
      </div>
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
          <p class="eyebrow">Цель работы</p>
          <UiIcon name="target" />
        </div>
        <span class="big-num" style="font-size: clamp(44px, 5vw, 68px)">{{ kpiNumber }}</span>
        <p style="margin: 0; color: #d7d7da">{{ pilot.kpi }}</p>
      </section>
    </div>

    <div class="pc__next" :class="`is-${pilot.status}`">
      <UiIcon :name="pilot.status === 'confirmed' ? 'check' : 'arrow'" :size="18" />
      <p><b>Сейчас:</b> {{ next }}</p>
    </div>

    <DomainWorkResults :pilot="pilot" :role="role" @changed="(list) => (results = list.length)" />

    <section class="card">
      <div class="row row--between" style="margin-bottom: 12px">
        <p class="eyebrow" style="margin: 0">AI / Ход работы</p>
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
          {{ role === 'entrepreneur' ? 'AI соберёт, что сделано за неделю и о чём стоит спросить исполнителя.' : 'Проверьте результат с AI до отправки — так меньше шансов, что заказчик его не примет.' }}
        </p>
      </Transition>

      <div v-if="!closed" style="margin-top: 16px">
        <button type="button" class="link small" style="background: none; border: 0; padding: 0; cursor: pointer" @click="showDemo = !showDemo">
          {{ role === 'developer' ? 'Проверить результат до отправки →' : 'Разобрать результат исполнителя →' }}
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
                <span class="caps">покрытие цели</span>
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
          <span>Принять результат</span>
          <span class="cta-bar__mid">Исполнитель получит ключ</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
        <button type="button" class="btn btn--danger" :class="{ 'is-loading': busy === 'fail' }" @click="fail">Цель не достигнута</button>
      </div>
      <div v-else-if="pilot.status === 'active'" class="card card--grey row row--between">
        <p style="margin: 0">Исполнитель работает. Принять результат можно после того, как он его отправит.</p>
        <button type="button" class="btn btn--danger btn--sm" :class="{ 'is-loading': busy === 'fail' }" @click="fail">Остановить работу</button>
      </div>
    </template>
    <template v-else>
      <button v-if="pilot.status === 'active'" type="button" class="cta-bar" :class="{ 'is-loading': busy === 'submit' }" @click="submit">
        <span>Отправить на проверку</span>
        <span class="cta-bar__mid">{{ results ? `Сдано: ${results}` : 'Сначала добавьте результат выше' }}</span>
        <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
      </button>
      <div v-else-if="pilot.status === 'awaiting_confirm'" class="card card--ice row" style="gap: 12px">
        <span class="dot dot--live text-accent" /> Ждём, пока заказчик проверит результат.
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

.pc__next {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  border-radius: 16px;
  background: var(--accent-soft);
  color: var(--accent-ink);
}

.pc__next p {
  margin: 0;
}

.pc__next.is-confirmed {
  background: var(--ok-soft);
  color: var(--ok);
}

.pc__next.is-failed {
  background: var(--warn-soft);
  color: var(--warn);
}

.pc__actions {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 10px;
  align-items: stretch;
}

@media (max-width: 640px) {
  .pc__next {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 18px;
  border-radius: 16px;
  background: var(--accent-soft);
  color: var(--accent-ink);
}

.pc__next p {
  margin: 0;
}

.pc__next.is-confirmed {
  background: var(--ok-soft);
  color: var(--ok);
}

.pc__next.is-failed {
  background: var(--warn-soft);
  color: var(--warn);
}

.pc__actions {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
