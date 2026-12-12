<script setup lang="ts">
import type { ExpertiseCategory } from '~/types/models'

definePageMeta({ layout: 'developer' })
const store = useDeveloperStore()
const draft = ref('')

const averageScore = computed(() => Math.round(
  store.categories.reduce((sum, item) => sum + item.score, 0) / Math.max(store.categories.length, 1),
))

const verdictLabel: Record<ExpertiseCategory['verdict'], string> = {
  expert: 'ЭКСПЕРТ',
  partial: 'СРЕДНИЙ',
  weak: 'НАЧАЛЬНЫЙ',
}

function blocks(score: number) {
  const filled = Math.round(score / 10)
  return Array.from({ length: 10 }, (_, index) => index < filled)
}

function add() {
  store.addCategory(draft.value)
  draft.value = ''
}
</script>

<template>
  <section class="expertise-page">
    <div class="section-head">
      <div>
        <div class="eyebrow">AI / ПРОФИЛЬ ЭКСПЕРТИЗЫ</div>
        <h1>Компетенции<br />подтверждены.</h1>
      </div>
      <div class="profile-score">
        <b>{{ averageScore }}</b>
        <span>ОБЩИЙ<br />ИНДЕКС</span>
      </div>
    </div>

    <div v-if="store.categories.length" class="expertise-list">
      <article v-for="(item, index) in store.categories" :key="item.id">
        <span>{{ String(index + 1).padStart(2, '0') }}</span>
        <div>
          <h3>{{ item.name }}</h3>
          <p>{{ item.evidenceIds.length }} доказательства · {{ item.aiRationale }}</p>
        </div>
        <strong>{{ verdictLabel[item.verdict] }}</strong>
        <div class="geo-meter" :aria-label="`${item.score} из 100`">
          <i v-for="(on, blockIndex) in blocks(item.score)" :key="blockIndex" :class="{ on }" />
        </div>
        <b>{{ item.score }}</b>
      </article>
    </div>
    <p v-else class="expertise-empty">Категорий нет. Добавьте экспертизу или пересчитайте её по доказательствам.</p>

    <div class="recommendation">
      <UiPixelIcon name="spark" />
      <div>
        <span>AI / РЕКОМЕНДАЦИЯ</span>
        <h3>Обновите профиль по доказательствам</h3>
        <p>AI пересчитает уровни категорий с учётом проектов, сертификатов и репозиториев.</p>
      </div>
      <button type="button" @click="store.refreshCategories()">ПЕРЕСЧИТАТЬ ПО AI</button>
    </div>

    <form class="category-form" @submit.prevent="add">
      <label for="new-category">ДОБАВИТЬ КАТЕГОРИЮ</label>
      <input id="new-category" v-model="draft" placeholder="Например, аналитика данных" />
      <button class="primary-btn" type="submit">ДОБАВИТЬ <UiPixelIcon name="arrow" :size="18" /></button>
    </form>
  </section>
</template>

<style scoped>
.category-form {
  display: grid;
  grid-template-columns: 180px minmax(0, 1fr) auto;
  align-items: center;
  gap: 16px;
  margin-top: 12px;
  padding: 20px 25px;
  border: 1px solid var(--ink);
  border-radius: 15px;
  background: #fff;
}

.category-form label {
  font: 700 9px/1.4 'IBM Plex Mono', monospace;
  letter-spacing: .08em;
}

.category-form input {
  min-height: 50px;
  padding: 0 16px;
  border: 1px solid #bdbdb9;
  background: #eeeeeb;
  color: var(--ink);
}

.expertise-empty {
  padding: 28px;
  border: 1px solid var(--ink);
  border-radius: 15px;
  color: #686865;
}

@media (max-width: 700px) {
  .category-form {
    grid-template-columns: 1fr;
  }
}
</style>
