<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const auth = useAuthStore()
const tasks = useTasksStore()

onMounted(() => {
  if (!tasks.loaded) void tasks.fetchAll()
})

const active = computed(
  () =>
    tasks.forEntrepreneur.find((t) => t.status === 'matching' || t.status === 'published') ||
    tasks.forEntrepreneur.find((t) => t.status !== 'draft') ||
    tasks.forEntrepreneur[0],
)

const pilot = computed(() => tasks.forEntrepreneur.find((t) => t.status === 'in_pilot'))

const greeting = computed(() => {
  const hour = new Date().getHours()
  const part = hour < 12 ? 'Доброе утро' : hour < 18 ? 'Добрый день' : 'Добрый вечер'
  const name = (auth.displayName || 'Алексей').split(/\s+/)[0]
  return `${part},`
})

const greetingName = computed(() => (auth.displayName || 'Алексей').split(/\s+/)[0] + '.')

function completeness(task: {
  pain: string
  constraints: string
  expectedResult: string
  kpi: string
  title: string
}) {
  const fields = [task.title, task.pain, task.constraints, task.expectedResult, task.kpi]
  const filled = fields.filter((f) => f?.trim()).length
  return Math.round((filled / fields.length) * 100)
}

const chartHeights = [42, 55, 48, 73, 68, 91, 86, 100]

const dateLabel = computed(() =>
  new Date()
    .toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })
    .toUpperCase(),
)
</script>

<template>
  <div>
    <section class="hero-row">
      <div>
        <div class="eyebrow">КАБИНЕТ ПРЕДПРИНИМАТЕЛЯ · {{ dateLabel }}</div>
        <h1>{{ greeting }}<br />{{ greetingName }}</h1>
      </div>
      <NuxtLink class="create-task" to="/entrepreneur/tasks/new">
        <span><UiPixelIcon name="spark" :size="34" /></span>
        <b>НОВАЯ ЗАДАЧА</b>
        <small>Сформулировать с AI</small>
        <UiPixelIcon name="arrow" :size="24" />
      </NuxtLink>
    </section>

    <section class="business-grid">
      <article v-if="active" class="main-task white-panel">
        <div class="panel-head">
          <span>АКТИВНАЯ ЗАДАЧА / 01</span>
          <span class="status" :class="active.unrealistic ? 'warn' : 'success'">
            {{ active.unrealistic ? 'AI РИСК' : 'AI ПРОВЕРЕНО' }}
          </span>
        </div>
        <h2>{{ active.title || 'Без названия' }}</h2>
        <div class="task-meta">
          <span>{{ (active.industry || 'отрасль').toUpperCase() }}</span>
          <span>БЮДЖЕТ ПИЛОТА</span>
          <span>СРОК 8 НЕД.</span>
        </div>
        <div class="task-bottom">
          <div>
            <b>{{ completeness(active) }}%</b>
            <small>ПОЛНОТА ТЗ</small>
          </div>
          <div class="micro-chart" aria-hidden="true">
            <i v-for="(h, i) in chartHeights" :key="i" :style="{ height: `${h}%` }" />
          </div>
          <NuxtLink :to="`/entrepreneur/tasks/${active.id}`">ОТКРЫТЬ ЗАДАЧУ →</NuxtLink>
        </div>
      </article>

      <article class="ai-panel dark-panel">
        <UiPixelIcon name="spark" />
        <span>AI / СТАТУС</span>
        <h3>
          <template v-if="active?.unrealistic">ТЗ пока нереалистично.</template>
          <template v-else>ТЗ реалистично.<br />Найдено 6<br />разработчиков.</template>
        </h3>
        <NuxtLink
          v-if="active"
          :to="`/entrepreneur/developers?taskId=${active.id}`"
        >
          СМОТРЕТЬ ПОДБОРКУ
        </NuxtLink>
      </article>

      <article v-if="pilot" class="pilot-mini dark-panel">
        <div class="panel-head">
          <span>ПИЛОТ / В РАБОТЕ</span>
          <b>12 ДНЕЙ</b>
        </div>
        <h3>{{ pilot.title }}</h3>
        <div class="dev-line">
          <div class="avatar">МВ</div>
          <span>Максим Ветров<small>AI / DATA ENGINEER</small></span>
        </div>
        <div class="linear"><span style="width: 68%" /></div>
        <div class="spread"><span>ПРОГРЕСС</span><b>68%</b></div>
      </article>

      <article class="notice-panel">
        <div>
          <span class="status">3 НОВЫХ</span>
          <UiPixelIcon name="doc" />
        </div>
        <h3>Уведомления</h3>
        <p>Разработчик добавил отчёт по этапу 02.</p>
        <NuxtLink to="/entrepreneur/notifications">ОТКРЫТЬ →</NuxtLink>
      </article>
    </section>
  </div>
</template>
