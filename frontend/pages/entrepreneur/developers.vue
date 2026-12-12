<script setup lang="ts">
import { mockMatches } from '~/mocks/match'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const taskId = computed(() => String(route.query.taskId || ''))
const list = computed(() =>
  taskId.value ? mockMatches.filter((m) => m.taskId === taskId.value) : mockMatches,
)

const filter = ref<'all' | 'ai' | 'free' | 'rating'>('all')
const filteredList = computed(() => list.value.filter((match) => {
  if (filter.value === 'ai') return match.categories.some((category) => /ai|nlp|llm/i.test(category))
  if (filter.value === 'free') return match.keyFree
  if (filter.value === 'rating') return match.matchPercent >= 80
  return true
}))

function initials(name: string) {
  return name.split(/\s+/).map((part) => part[0]).join('').slice(0, 2).toUpperCase()
}
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <div class="eyebrow">AI / ПОДБОР</div>
        <h1>Подходящие<br />разработчики.</h1>
      </div>
      <p>{{ list.length }} специалиста в подборке.<br />Экспертиза подтверждена проектами.</p>
    </div>

    <div class="filter-bar" aria-label="Фильтры разработчиков">
      <button type="button" :class="{ active: filter === 'all' }" @click="filter = 'all'">
        ВСЕ / {{ String(list.length).padStart(2, '0') }}
      </button>
      <button type="button" :class="{ active: filter === 'ai' }" @click="filter = 'ai'">AI-ИНТЕГРАЦИИ</button>
      <button type="button" :class="{ active: filter === 'free' }" @click="filter = 'free'">КЛЮЧ СВОБОДЕН</button>
      <button type="button" :class="{ active: filter === 'rating' }" @click="filter = 'rating'">РЕЙТИНГ 80+</button>
    </div>

    <div v-if="filteredList.length" class="dev-list">
      <article v-for="(match, index) in filteredList" :key="`${match.taskId}-${match.developerId}`">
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
        <div class="match">
          <b>{{ match.matchPercent }}</b>
          <span>% MATCH</span>
        </div>
        <button type="button" @click="navigateTo(`/developers/${match.developerId}`)">ПРОФИЛЬ →</button>
      </article>
    </div>
    <p v-else class="matching-empty">По выбранному фильтру разработчиков нет.</p>
  </section>
</template>

<style scoped>
.filter-bar button {
  cursor: pointer;
}

.matching-empty {
  padding: 28px;
  border: 1px solid var(--ink);
  border-radius: 15px;
  color: #686865;
}
</style>
