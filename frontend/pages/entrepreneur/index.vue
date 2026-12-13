<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Кабинет — Ключ' })

const auth = useAuthStore()
const tasks = useTasksStore()
const pilots = usePilotsStore()
const notifications = useNotificationsStore()
const names = useDevNames()
const chats = useChatsStore()
const loading = ref(true)

const today = new Date().toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })

onMounted(async () => {
  try {
    await Promise.all([tasks.fetchAll(true), pilots.fetchAll()])
    const focus = focusTask.value
    if (focus && ['published', 'matching'].includes(focus.status)) tasks.fetchMatches(focus.id).catch(() => undefined)
    if (focus) tasks.aiReview(focus.id).catch(() => undefined)
    names.load(pilots.items.map((p) => p.developerId))
  } catch (e) {
    useToast().error(e)
  } finally {
    loading.value = false
  }
})

/** the task to show first: in matching/published, else the latest one */
const focusTask = computed(
  () => tasks.items.find((t) => ['matching', 'published'].includes(t.status)) || tasks.items.find((t) => t.status !== 'done') || tasks.items[0],
)
const focusReview = computed(() => (focusTask.value ? tasks.reviews[focusTask.value.id] : undefined))
const focusMatches = computed(() => (focusTask.value ? tasks.matches[focusTask.value.id] || [] : []))
const runningPilot = computed(() => pilots.running[0])
const activeCount = computed(() => tasks.active.length + pilots.running.length)
const latestNote = computed(() => notifications.items.find((n) => !n.read) || notifications.items[0])

function pilotProgress(status: string) {
  return status === 'awaiting_confirm' ? 85 : status === 'confirmed' ? 100 : 55
}
</script>

<template>
  <div class="page">
    <div class="grid-side">
      <section class="card card--hero">
        <div class="card__top">
          <p class="eyebrow">Кабинет предпринимателя · {{ today }}</p>
          <span class="card__icon"><UiIcon name="grid" :size="22" /></span>
        </div>
        <h1 class="display title-in">
          <span><span>{{ greeting() }},</span></span>
          <span><span>{{ auth.firstName || 'коллега' }}.</span></span>
        </h1>
        <p class="caps text-accent" style="margin: 22px 0 0">
          ✦ {{ activeCount }} {{ plural(activeCount, ['активный процесс', 'активных процесса', 'активных процессов']) }}
        </p>
      </section>

      <NuxtLink to="/entrepreneur/tasks/new" class="card card--blue card--hover tile new-task">
        <span class="new-task__diamond" />
        <div>
          <p class="caps" style="margin: 0 0 8px">Новая задача</p>
          <p style="margin: 0; font-size: 17px">Сформулировать с AI</p>
          <UiIcon name="arrow" :size="22" class="new-task__arrow" />
        </div>
      </NuxtLink>
    </div>

    <UiSkeleton v-if="loading" :rows="2" :height="200" />

    <template v-else-if="focusTask">
      <div class="grid-side">
        <NuxtLink v-reveal :to="`/entrepreneur/tasks/${focusTask.id}`" class="card card--hover">
          <div class="card__top">
            <p class="eyebrow eyebrow--accent">
              Активная задача · {{ focusReview && !focusReview.unrealistic ? 'проверено AI' : TASK_STATUS[focusTask.status] }}
            </p>
            <span class="card__icon"><UiIcon name="doc" /></span>
          </div>
          <h2 class="display display--md text-accent focus-title">{{ focusTask.title || 'Без названия' }}</h2>
          <div class="grid-3 focus-chips">
            <span class="pill pill--accent">{{ focusTask.industry || 'отрасль не указана' }}</span>
            <span class="pill">{{ TASK_STATUS[focusTask.status] }}</span>
            <span class="pill">
              {{ focusTask.expiresAt ? `Срок ${daysUntil(focusTask.expiresAt)} дн.` : 'Не опубликована' }}
            </span>
          </div>
          <div class="card__foot">
            <span class="caps text-accent focus-score">
              <template v-if="focusReview?.qualityScore != null">Качество описания <UiCountUp :value="focusReview.qualityScore" />/100</template>
              <template v-else>{{ focusTask.aiFlags.length ? `${focusTask.aiFlags.length} замечаний AI` : 'Замечаний нет' }}</template>
            </span>
            <span class="caps">Открыть задачу →</span>
          </div>
        </NuxtLink>

        <section v-reveal="1" class="card card--dark tile">
          <p class="eyebrow">✦ AI / Статус</p>
          <h3 class="h2" style="font-size: 26px">
            <template v-if="focusTask.status === 'draft'">ТЗ в черновике. Завершите и опубликуйте.</template>
            <template v-else-if="focusTask.unrealistic">Задачу нужно дописать.</template>
            <template v-else>
              Найдено {{ focusMatches.length }} {{ plural(focusMatches.length, ['исполнитель', 'исполнителя', 'исполнителей']) }}.
            </template>
          </h3>
          <NuxtLink
            :to="focusTask.status === 'draft' ? `/entrepreneur/tasks/compose?id=${focusTask.id}` : `/entrepreneur/developers?taskId=${focusTask.id}`"
            class="btn btn--light btn--block"
          >
            {{ focusTask.status === 'draft' ? 'Дописать задачу' : 'Смотреть исполнителей' }}
          </NuxtLink>
        </section>
      </div>

      <div class="grid-side">
        <NuxtLink v-if="runningPilot" v-reveal="2" to="/entrepreneur/pilots" class="card card--dark card--hover">
          <p class="eyebrow">В работе · {{ PILOT_STATUS[runningPilot.status] }}</p>
          <h3 class="h2">{{ tasks.byId(runningPilot.taskId)?.title || 'Работа' }}</h3>
          <p class="muted" style="margin: 0 0 18px">
            {{ initialsOf(names.name(runningPilot.developerId)) }} &nbsp; {{ names.name(runningPilot.developerId) }} · цель: {{ runningPilot.kpi }}
          </p>
          <div class="inset">
            <p class="caps" style="margin: 0 0 10px">Прогресс {{ pilotProgress(runningPilot.status) }}%</p>
            <div class="bar"><span :style="{ width: `${pilotProgress(runningPilot.status)}%` }" /></div>
          </div>
        </NuxtLink>
        <NuxtLink v-else v-reveal="2" to="/entrepreneur/chats" class="card card--dark card--hover">
          <p class="eyebrow">Сообщения{{ chats.unread ? ` · ${chats.unread} новых` : '' }}</p>
          <h3 class="h2">{{ chats.items.length ? 'Переписка с исполнителями' : 'Пока ничего не в работе' }}</h3>
          <p class="muted" style="margin: 0">
            {{ chats.items.length ? 'Договоритесь о деталях и начните работу прямо из чата.' : 'Напишите исполнителю из подборки — договоритесь в чате и начните работу.' }}
          </p>
        </NuxtLink>

        <NuxtLink v-reveal="3" to="/entrepreneur/notifications" class="card card--grey card--hover tile">
          <div class="card__top">
            <p class="eyebrow eyebrow--accent">{{ notifications.unread }} новых</p>
            <span class="card__icon"><UiIcon name="bell" /></span>
          </div>
          <h3 class="h2" style="font-size: 26px">Уведомления</h3>
          <div class="inset" style="background: #fff">
            <p style="margin: 0; font-weight: 600">{{ latestNote?.text || 'Новых событий нет' }}</p>
            <p class="caps" style="margin: 8px 0 0">Открыть →</p>
          </div>
        </NuxtLink>
      </div>
    </template>

    <UiEmpty v-else title="Начните с первой задачи" text="Опишите проблему бизнеса — AI поможет превратить её в задачу с понятным результатом." icon="spark">
      <NuxtLink to="/entrepreneur/tasks/new" class="btn">Новая задача <UiIcon name="arrow" :size="16" class="arrow" /></NuxtLink>
    </UiEmpty>
  </div>
</template>

<style scoped>
.new-task {
  justify-content: space-between;
  gap: 24px;
  min-height: 240px;
}

.new-task__diamond {
  width: 36px;
  height: 36px;
  margin: 8px;
  border: 3px solid #fff;
  border-radius: 5px;
  transform: rotate(45deg);
  transition: transform 0.6s var(--ease);
}

.new-task:hover .new-task__diamond {
  transform: rotate(225deg);
}

.new-task__arrow {
  margin-top: 14px;
  transition: transform 0.35s var(--ease);
}

.new-task:hover .new-task__arrow {
  transform: translateX(8px);
}

.focus-title {
  font-size: clamp(26px, 3.6vw, 44px);
  margin-bottom: 18px;
}

.focus-chips .pill {
  justify-content: flex-start;
  min-height: 38px;
  border-radius: 10px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.focus-score {
  font-size: 18px;
}
</style>
