<script setup lang="ts">
import type { AiTaskReview, Task, TaskRewriteSuggestion, TaskWrite } from '~/types/models'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const router = useRouter()
const tasks = useTasksStore()
const pilots = usePilotsStore()
const chats = useChatsStore()
const toast = useToast()

const id = computed(() => String(route.params.id))
const task = computed<Task | undefined>(() => tasks.byId(id.value))
useHead({ title: () => `${task.value?.title || 'Задача'} — Ключ` })

const loading = ref(true)
const notFound = ref(false)
/** AI check animation (Figma «Проверяем реалистичность ТЗ») */
const checkStage = ref(-1)
const review = ref<AiTaskReview | null>(null)
const suggestions = ref<TaskRewriteSuggestion[]>([])
const publishing = ref(false)
const needForce = ref(false)
const matchesLoading = ref(false)
const applying = ref('')
const freezing = ref(false)

const isDraft = computed(() => task.value?.status === 'draft' || task.value?.status === 'expired')
const showVerdict = computed(() => isDraft.value || route.query.check === '1')
const matches = computed(() => tasks.matches[id.value] || [])
const taskPilots = computed(() => pilots.forTask(id.value))
const taskChats = computed(() => chats.forTask(id.value))

/** parts of the score come from the server rules: the same text always gets the same numbers */
const completeness = computed(() => review.value?.scores?.completeness ?? 0)
const kpiScore = computed(() => review.value?.scores?.result ?? 0)
const conditionsScore = computed(() => review.value?.scores?.conditions ?? 0)
const quality = computed(() => review.value?.qualityScore ?? 0)
const budgetLabel = computed(() => (task.value?.budget ? `${task.value.budget.toLocaleString('ru-RU')} ₽` : 'по договорённости'))

async function runCheck() {
  checkStage.value = 0
  const timer = (ms: number) => new Promise((r) => setTimeout(r, ms))
  const work = Promise.all([
    tasks.aiReview(id.value).then((r) => (review.value = r)),
    tasks
      .rewrite(id.value)
      .then((r) => (suggestions.value = r.suggestions))
      .catch(() => (suggestions.value = [])),
  ])
  await timer(700)
  checkStage.value = 1
  await timer(700)
  checkStage.value = 2
  try {
    await work
  } catch (e) {
    toast.error(e)
  }
  checkStage.value = 3
}

async function loadMatches() {
  matchesLoading.value = true
  try {
    await tasks.fetchMatches(id.value)
  } catch (e) {
    toast.error(e)
  } finally {
    matchesLoading.value = false
  }
}

onMounted(async () => {
  try {
    await tasks.fetchOne(id.value)
    pilots.fetchAll().catch(() => undefined)
    chats.fetchAll().catch(() => undefined)
  } catch (e) {
    notFound.value = true
    toast.error(e)
    return
  } finally {
    loading.value = false
  }
  if (showVerdict.value) runCheck()
  else loadMatches()
})

async function publish(force = false) {
  publishing.value = true
  try {
    await tasks.publish(id.value, force)
    needForce.value = false
    toast.ok(force ? 'Опубликовано с пометкой «без одобрения AI»' : 'Задача опубликована — ищем исполнителей')
    router.replace({ query: {} })
    loadMatches()
  } catch (e) {
    if (e instanceof ApiError && e.code === 'task_unrealistic') {
      needForce.value = true
      const d = e.detail as { hints?: string[] } | undefined
      if (d?.hints?.length && review.value) review.value.hints = d.hints
    }
    toast.error(e)
  } finally {
    publishing.value = false
  }
}

async function apply(s: TaskRewriteSuggestion) {
  if (!(s.field in FIELD_LABEL)) return
  applying.value = s.field
  try {
    await tasks.patch(id.value, { [s.field]: s.suggestion } as TaskWrite)
    suggestions.value = suggestions.value.filter((x) => x !== s)
    review.value = await tasks.aiReview(id.value)
    toast.ok(`«${FIELD_LABEL[s.field]}» обновлено`)
  } catch (e) {
    toast.error(e)
  } finally {
    applying.value = ''
  }
}

async function toggleFreeze() {
  if (!task.value) return
  freezing.value = true
  try {
    if (task.value.frozen) await tasks.unfreeze(id.value)
    else await tasks.freeze(id.value, 'Пауза от заказчика')
    toast.ok(task.value.frozen ? 'Задача на паузе — таймер остановлен' : 'Задача снова активна')
  } catch (e) {
    toast.error(e)
  } finally {
    freezing.value = false
  }
}

const CHECK_STAGES = [
  { title: 'Изучаем материалы', text: 'Разбираем описание задачи, чтобы выделить требования и ограничения.' },
  { title: 'Сверяем ограничения и результат', text: 'Сопоставляем ограничения, срок и цифру результата.' },
  { title: 'Составляем профиль', text: 'Объединяем выводы проверки в единый профиль задачи.' },
]
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="160" />
    <UiEmpty v-else-if="notFound || !task" title="Задача не найдена" text="Возможно, она удалена или принадлежит другому аккаунту." icon="doc">
      <NuxtLink to="/entrepreneur/tasks" class="btn btn--dark">К задачам</NuxtLink>
    </UiEmpty>

    <template v-else>
      <!-- ===== AI check in progress ===== -->
      <template v-if="showVerdict && checkStage < 3">
        <div class="grid-side">
          <section class="card card--dark card--hero">
            <p class="eyebrow eyebrow--accent" style="color: #8fb0ff">AI / Анализ</p>
            <h1 class="display display--md title-in"><span><span>Проверяем</span></span><span><span>описание задачи</span></span></h1>
          </section>
          <section class="card card--dark tile">
            <p class="eyebrow">Прогресс проверки</p>
            <span class="big-num" style="font-size: 54px">{{ Math.max(checkStage, 0) }} из 3</span>
            <div class="row" style="gap: 6px; flex-wrap: nowrap">
              <span v-for="i in 3" :key="i" class="chk-seg" :class="{ on: i <= checkStage }" />
            </div>
            <p class="small muted" style="margin: 0">этапа завершены</p>
          </section>
        </div>
        <section class="card">
          <h2 class="h2">Этапы проверки</h2>
          <div class="stack">
            <div v-for="(s, i) in CHECK_STAGES" :key="s.title" class="chk-row" :class="{ 'is-active': i === checkStage, 'is-done': i < checkStage }">
              <span class="chk-n">{{ String(i + 1).padStart(2, '0') }}</span>
              <div style="flex: 1">
                <strong class="h3">{{ s.title }}</strong>
                <p class="muted small" style="margin: 0">{{ s.text }}</p>
              </div>
              <span class="pill" :class="i < checkStage ? 'pill--accent' : i === checkStage ? 'pill--solid' : ''">
                {{ i < checkStage ? '✓ Готово' : i === checkStage ? 'В процессе' : 'Ожидает' }}
              </span>
            </div>
          </div>
        </section>
      </template>

      <!-- ===== AI verdict ===== -->
      <template v-else-if="showVerdict">
        <div class="grid-side grid-side--narrow">
          <section class="card card--hero">
            <div class="card__top">
              <p class="eyebrow">Проверка AI · {{ task.title }}</p>
              <NuxtLink :to="`/entrepreneur/tasks/compose?id=${task.id}`" class="btn btn--grey btn--sm">Править</NuxtLink>
            </div>
            <h1 class="display display--md title-in">
              <template v-if="!task.unrealistic"><span><span>Задача</span></span><span><span>реалистична.</span></span></template>
              <template v-else><span><span>Задачу нужно</span></span><span><span class="accent">доработать.</span></span></template>
            </h1>
            <p class="lead">
              {{ task.unrealistic ? 'Не хватает деталей, без которых результат нельзя будет честно проверить.' : 'Требования понятны, результат измерим — можно искать исполнителя.' }}
            </p>
          </section>
          <UiStatTile :value="quality" label="Качество описания" tone="blue" suffix="" eyebrow="/ 100" />
        </div>

        <div class="grid-4">
          <section v-reveal class="card tile">
            <div class="card__top"><p class="eyebrow">01 / Полнота</p><span class="card__icon"><UiIcon name="doc" /></span></div>
            <h3 class="h3">Обязательные разделы заполнены</h3>
            <span class="big-num text-accent" style="font-size: 48px"><UiCountUp :value="completeness" />%</span>
            <div class="bar"><span :style="{ width: `${completeness}%` }" /></div>
          </section>
          <section v-reveal="1" class="card tile">
            <div class="card__top"><p class="eyebrow">02 / Результат</p><span class="card__icon"><UiIcon name="target" /></span></div>
            <h3 class="h3">{{ kpiScore >= 80 ? 'Результат измерим' : 'Нужна цифра результата' }}</h3>
            <span class="big-num text-accent" style="font-size: 48px"><UiCountUp :value="kpiScore" />%</span>
            <div class="bar"><span :style="{ width: `${kpiScore}%` }" /></div>
          </section>
          <section v-reveal="2" class="card tile">
            <div class="card__top"><p class="eyebrow">03 / Срок и цена</p><span class="card__icon"><UiIcon name="clock" /></span></div>
            <h3 class="h3">{{ conditionsScore >= 80 ? 'Срок, бюджет и результат заданы' : 'Уточните срок и бюджет' }}</h3>
            <span class="big-num text-accent" style="font-size: 48px"><UiCountUp :value="conditionsScore" />%</span>
            <div class="bar"><span :style="{ width: `${conditionsScore}%` }" /></div>
          </section>
          <section v-reveal="3" class="card card--dark tile">
            <div class="card__top"><p class="eyebrow">04 / Замечания</p><UiIcon :name="task.aiFlags.length ? 'flag' : 'check'" /></div>
            <h3 class="h3">{{ task.aiFlags.length ? task.aiFlags.slice(0, 2).join(', ') : 'Замечаний нет' }}</h3>
            <span class="big-num" style="font-size: 48px">{{ task.aiFlags.length }}</span>
          </section>
        </div>

        <section v-if="suggestions.length || review?.hints?.length" v-reveal class="card card--ice">
          <p class="eyebrow eyebrow--accent">Что улучшить</p>
          <TransitionGroup name="list" tag="div" class="stack">
            <div v-for="s in suggestions.slice(0, 3)" :key="s.field + s.suggestion" class="sugg">
              <div style="flex: 1">
                <p class="caps text-accent" style="margin: 0 0 4px">{{ FIELD_LABEL[s.field] || s.field }}</p>
                <h3 class="h3">{{ s.suggestion }}</h3>
                <p class="muted small" style="margin: 0">{{ s.reason }}</p>
              </div>
              <button v-if="FIELD_LABEL[s.field]" type="button" class="btn btn--light btn--sm" :class="{ 'is-loading': applying === s.field }" @click="apply(s)">
                Подставить
              </button>
            </div>
          </TransitionGroup>
          <ul v-if="!suggestions.length && review?.hints?.length" class="bullets">
            <li v-for="h in review.hints" :key="h">{{ h }}</li>
          </ul>
        </section>

        <template v-if="isDraft">
          <button type="button" class="cta-bar" :class="{ 'is-loading': publishing }" @click="publish(false)">
            <span>{{ task.status === 'expired' ? 'Опубликовать снова' : 'Опубликовать и найти исполнителей' }}</span>
            <span class="cta-bar__mid">Подбор по подтверждённому опыту</span>
            <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
          </button>
          <Transition name="fade">
            <div v-if="needForce" class="card card--soft row row--between">
              <p style="margin: 0; max-width: 620px">
                AI не одобрил задачу: исполнителю не хватит деталей. Лучше дописать результат и проблему.
                Если всё же опубликовать — на карточке будет пометка «опубликовано без одобрения AI».
              </p>
              <button type="button" class="btn btn--danger" :class="{ 'is-loading': publishing }" @click="publish(true)">Опубликовать с пометкой</button>
            </div>
          </Transition>
        </template>
        <button v-else type="button" class="cta-bar" @click="router.replace({ query: {} }); loadMatches()">
          <span>Найти исполнителей</span>
          <span class="cta-bar__mid">Задача уже опубликована</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
      </template>

      <!-- ===== published task ===== -->
      <template v-else>
        <div class="grid-side grid-side--narrow">
          <section class="card card--hero">
            <div class="card__top">
              <p class="eyebrow eyebrow--accent">{{ task.industry || 'Задача' }} · {{ TASK_STATUS[task.status] }}</p>
              <span v-if="task.publishedForced" class="pill pill--warn" title="Опубликовано вопреки замечаниям AI">Без одобрения AI</span>
              <div class="row" style="gap: 6px">
                <NuxtLink :to="`/entrepreneur/tasks/compose?id=${task.id}`" class="btn btn--grey btn--sm">Править</NuxtLink>
                <button type="button" class="btn btn--grey btn--sm" :class="{ 'is-loading': freezing }" @click="toggleFreeze">
                  {{ task.frozen ? 'Разморозить' : 'Пауза' }}
                </button>
              </div>
            </div>
            <h1 class="display display--md title-in"><span><span>{{ task.title }}</span></span></h1>
            <p v-if="task.frozen" class="form-note" style="margin: 18px 0 0">Задача заморожена{{ task.frozenReason ? `: ${task.frozenReason}` : '' }}. Таймер смысла на паузе.</p>
          </section>
          <section class="card card--blue tile">
            <template v-if="['published', 'matching'].includes(task.status) || task.frozen">
              <p class="eyebrow">Открыта для откликов ещё</p>
              <UiCountdown v-if="task.expiresAt && !task.frozen" :to="task.expiresAt" compact />
              <span v-else class="big-num" style="font-size: 44px">Пауза</span>
              <p class="small" style="margin: 0; opacity: 0.85">Потом задача уйдёт в архив.</p>
            </template>
            <template v-else>
              <p class="eyebrow">Статус</p>
              <span class="h2" style="margin: 0">{{ TASK_STATUS[task.status] }}</span>
            </template>
          </section>
        </div>

        <div class="grid-4">
          <section v-for="(f, i) in (['pain', 'constraints', 'kpi', 'expectedResult'] as const)" :key="f" v-reveal="i" class="card" :class="{ 'card--dark': f === 'kpi' }">
            <p class="eyebrow" :class="{ 'eyebrow--accent': f !== 'kpi' }">{{ FIELD_LABEL[f] }}</p>
            <p style="margin: 0; line-height: 1.45">{{ task[f] || '—' }}</p>
          </section>
        </div>
        <section class="card card--grey row row--between">
          <div>
            <p class="eyebrow" style="margin: 0 0 4px">Бюджет</p>
            <strong class="h3" style="margin: 0">{{ budgetLabel }}</strong>
          </div>
          <NuxtLink v-if="taskChats.length" :to="{ path: '/entrepreneur/chats', query: { id: taskChats[0].id } }" class="btn btn--dark btn--sm">
            <UiIcon name="chat" :size="14" /> Переписка по задаче ({{ taskChats.length }})
          </NuxtLink>
        </section>

        <section v-if="taskPilots.length" class="card card--dark row row--between">
          <div>
            <p class="eyebrow">Работа по задаче</p>
            <h3 class="h3">{{ PILOT_STATUS[taskPilots[0].status] }} · результат: {{ taskPilots[0].kpi }}</h3>
          </div>
          <NuxtLink to="/entrepreneur/pilots" class="btn btn--light">Ход работы →</NuxtLink>
        </section>

        <section>
          <div class="row row--between" style="margin: 18px 0 14px">
            <h2 class="h2" style="margin: 0">Подходящие исполнители</h2>
            <button type="button" class="btn btn--grey btn--sm" :class="{ 'is-loading': matchesLoading }" @click="loadMatches">Обновить подбор</button>
          </div>
          <UiSkeleton v-if="matchesLoading && !matches.length" :rows="3" :height="92" />
          <div v-else-if="matches.length" class="stack stagger">
            <DomainMatchRow v-for="(m, i) in matches" :key="m.developerId" :match="m" :task-id="task.id" :index="i" />
          </div>
          <UiEmpty v-else title="Пока никого" text="Исполнителей с подтверждённым опытом по такой задаче пока нет. Подборка обновится, когда появятся новые проверенные профили." icon="search" />
        </section>
      </template>
    </template>
  </div>
</template>

<style scoped>
.chk-seg {
  flex: 1;
  height: 6px;
  border-radius: 6px;
  background: var(--dark-3);
  transition: background-color 0.5s var(--ease);
}

.chk-seg.on {
  background: #6d97ff;
}

.chk-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 18px;
  border: 1px solid transparent;
  border-radius: 16px;
  background: var(--surface-2);
  transition: all 0.4s var(--ease);
}

.chk-row.is-active {
  border-color: #b9ccf8;
  background: var(--accent-soft);
}

.chk-n {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: #fff;
  color: var(--accent);
  font-weight: 800;
  transition: all 0.4s var(--ease);
}

.chk-row.is-active .chk-n {
  background: var(--accent);
  color: #fff;
}

.sugg {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid #cfdcf7;
}

.sugg:last-child {
  border-bottom: 0;
}
</style>
