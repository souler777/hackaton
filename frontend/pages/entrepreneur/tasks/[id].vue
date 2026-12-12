<script setup lang="ts">
import { mockMatches } from '~/mocks/match'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const tasks = useTasksStore()
const id = computed(() => String(route.params.id))
const task = computed(() => tasks.byId(id.value))
const matches = computed(() => mockMatches.filter((m) => m.taskId === id.value || task.value?.status === 'matching'))

const auditCards = computed(() => {
  if (!task.value) return []
  return [
    { index: '01', label: 'БОЛЬ', text: task.value.pain, filled: Boolean(task.value.pain.trim()) },
    { index: '02', label: 'ОГРАНИЧЕНИЯ', text: task.value.constraints, filled: Boolean(task.value.constraints.trim()) },
    { index: '03', label: 'РЕЗУЛЬТАТ', text: task.value.expectedResult, filled: Boolean(task.value.expectedResult.trim()) },
    { index: '04', label: 'KPI', text: task.value.kpi, filled: Boolean(task.value.kpi.trim()) },
  ]
})

const qualityScore = computed(() => {
  if (!task.value) return 0
  const completeness = auditCards.value.filter((card) => card.filled).length * 25
  if (task.value.unrealistic) return Math.min(completeness, 45)
  return Math.max(0, completeness - task.value.aiFlags.length * 4)
})

function initials(name: string) {
  return name.split(/\s+/).map((part) => part[0]).join('').slice(0, 2).toUpperCase()
}

onMounted(async () => {
  if (!tasks.loaded) await tasks.fetchAll()
  if (task.value) await tasks.runAiReview(task.value.id)
})
</script>

<template>
  <section v-if="task" class="analysis-page">
    <div class="verdict">
      <div>
        <div class="eyebrow">AI / ВЕРДИКТ · {{ task.status }}</div>
        <h1>{{ task.unrealistic ? 'Нужны' : 'Задача' }}<br />{{ task.unrealistic ? 'уточнения.' : 'реалистична.' }}</h1>
        <p class="verdict__task">{{ task.title || 'Без названия' }}</p>
        <p>
          {{ task.unrealistic
            ? 'AI нашёл противоречия в требованиях. Уточните исходные данные перед подбором.'
            : 'Требования структурированы. Проверьте рекомендации AI и переходите к подбору.' }}
        </p>
      </div>
      <div class="score-ring" :aria-label="`Качество ТЗ: ${qualityScore} из 100`">
        <b>{{ qualityScore }}</b>
        <span>/ 100</span>
        <small>КАЧЕСТВО ТЗ</small>
      </div>
    </div>

    <div class="audit-grid">
      <article
        v-for="card in auditCards"
        :key="card.label"
        :class="{ inverse: !card.filled }"
      >
        <span>{{ card.index }} / {{ card.label }}</span>
        <h3>{{ card.text || 'Раздел пока не заполнен' }}</h3>
        <b>{{ card.filled ? '100%' : '0%' }}</b>
        <div class="linear"><span :style="{ width: card.filled ? '100%' : '0%' }" /></div>
      </article>
    </div>

    <div class="recommendation">
      <UiPixelIcon name="spark" />
      <div>
        <span>РЕКОМЕНДАЦИЯ AI</span>
        <template v-if="task.aiFlags.length">
          <h3 v-for="flag in task.aiFlags" :key="flag">{{ flag }}</h3>
        </template>
        <h3 v-else>Критичных замечаний не найдено</h3>
        <p>При необходимости вернитесь в конструктор и уточните исходные данные.</p>
      </div>
      <NuxtLink class="recommendation__action" :to="`/entrepreneur/tasks/roadmap?id=${task.id}`">
        ПРАВИТЬ ТЗ
      </NuxtLink>
    </div>

    <NuxtLink class="wide-action" :to="`/entrepreneur/developers?taskId=${task.id}`">
      НАЙТИ РАЗРАБОТЧИКОВ
      <span>{{ matches.length }} ПОДХОДЯЩИХ</span>
      <UiPixelIcon name="arrow" />
    </NuxtLink>

    <section class="analysis-matches">
      <div class="section-head">
        <div>
          <div class="eyebrow">СТАТУС МАТЧИНГА</div>
          <h1>Подходящие<br />исполнители.</h1>
        </div>
        <p>Подтверждённая экспертиза<br />под вашу бизнес-задачу.</p>
      </div>
      <div v-if="matches.length" class="dev-list">
        <article v-for="(match, index) in matches" :key="`${match.taskId}-${match.developerId}`">
          <span class="list-num">{{ String(index + 1).padStart(2, '0') }}</span>
          <div class="avatar large">{{ initials(match.name) }}</div>
          <div class="dev-name">
            <h2>{{ match.name }}</h2>
            <p>{{ match.specialty }}</p>
          </div>
          <div class="skill-proof">
            <small>ПОДТВЕРЖДЕНО</small>
            <b>{{ match.projects }} проекта</b>
            <span>{{ match.keysLabel }}</span>
          </div>
          <div class="match"><b>{{ match.matchPercent }}</b><span>% MATCH</span></div>
          <button type="button" @click="navigateTo(`/developers/${match.developerId}`)">ПРОФИЛЬ →</button>
        </article>
      </div>
      <p v-else class="analysis-empty">Подбор ещё не запущен — опубликуйте задачу.</p>
    </section>
  </section>
  <p v-else class="analysis-empty">Задача не найдена.</p>
</template>

<style scoped>
.verdict__task {
  margin: 28px 0 14px;
  color: var(--ink);
  font-size: 22px;
  font-weight: 600;
}

.recommendation__action {
  padding: 13px 18px;
  border: 1px solid #555;
  border-radius: 99px;
  color: #fff;
  font-size: 8px;
  text-decoration: none;
  white-space: nowrap;
}

.analysis-matches {
  margin-top: 64px;
}

.analysis-empty {
  padding: 28px;
  border: 1px solid var(--ink);
  border-radius: 15px;
  color: #686865;
}

@media (max-width: 600px) {
  .recommendation {
    grid-template-columns: 35px 1fr;
  }

  .recommendation__action {
    grid-column: 2;
    justify-self: start;
  }
}
</style>
