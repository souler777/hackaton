<script setup lang="ts">
import { mockMatches } from '~/mocks/match'
import MatchCard from '~/components/domain/match/MatchCard.vue'
import AiHintPanel from '~/components/domain/task/AiHintPanel.vue'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const tasks = useTasksStore()
const id = computed(() => String(route.params.id))
const task = computed(() => tasks.byId(id.value))
const matches = computed(() => mockMatches.filter((m) => m.taskId === id.value || task.value?.status === 'matching'))

onMounted(() => {
  if (task.value) tasks.runAiReview(task.value.id)
})
</script>

<template>
  <div v-if="task">
    <p class="eyebrow">Страница проблемы · {{ task.status }}</p>
    <h1 class="display">{{ task.title || 'Без названия' }}</h1>

    <div class="roadmap-layout">
      <div class="stack">
        <section class="panel">
          <p class="eyebrow">Боль</p>
          <p>{{ task.pain || '—' }}</p>
        </section>
        <section class="panel">
          <p class="eyebrow">Ограничения</p>
          <p>{{ task.constraints || '—' }}</p>
        </section>
        <section class="panel">
          <p class="eyebrow">Результат</p>
          <p>{{ task.expectedResult || '—' }}</p>
        </section>
        <section class="panel">
          <p class="eyebrow">KPI</p>
          <p>{{ task.kpi || '—' }}</p>
        </section>
        <div class="row">
          <NuxtLink class="btn btn--ghost" :to="`/entrepreneur/tasks/roadmap?id=${task.id}`">
            Править roadmap
          </NuxtLink>
          <NuxtLink class="btn" to="/entrepreneur/developers">К разработчикам →</NuxtLink>
        </div>
      </div>
      <AiHintPanel :hints="task.aiFlags.length ? task.aiFlags : ['Замечаний нет']" :unrealistic="task.unrealistic" />
    </div>

    <section style="margin-top: 48px">
      <p class="eyebrow">Статус матчинга</p>
      <h2 style="margin-top: 0">Подходящие исполнители</h2>
      <div class="stack">
        <MatchCard v-for="m in matches" :key="m.developerId" :match="m" />
        <p v-if="!matches.length" class="muted">Подбор ещё не запущен — опубликуйте задачу.</p>
      </div>
    </section>
  </div>
  <p v-else class="muted">Задача не найдена.</p>
</template>
