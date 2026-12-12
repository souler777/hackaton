<script setup lang="ts">
import type { ExpertiseCategory } from '~/types/models'

const props = defineProps<{
  items: ExpertiseCategory[]
  editable?: boolean
}>()

const store = useDeveloperStore()
const draft = ref('')

const verdictLabel: Record<ExpertiseCategory['verdict'], string> = {
  expert: 'эксперт',
  partial: 'средний',
  weak: 'новичок',
}

function blocks(score: number) {
  const filled = Math.round(score / 10)
  return Array.from({ length: 10 }, (_, i) => i < filled)
}

function add() {
  store.addCategory(draft.value)
  draft.value = ''
}
</script>

<template>
  <section class="dev-card">
    <div class="dev-row">
      <div>
        <p class="dev-kicker">По уровню экспертизы</p>
        <h2>Компетенции подтверждены.</h2>
      </div>
      <p class="dev-score">
        {{ Math.round(items.reduce((sum, item) => sum + item.score, 0) / Math.max(items.length, 1)) }}
        <span>средний балл</span>
      </p>
    </div>
    <ul class="dev-list">
      <li v-for="item in items" :key="item.id">
        <div class="dev-row">
          <div>
            <strong>{{ item.name }}</strong>
            <p class="dev-muted">{{ verdictLabel[item.verdict] }} · {{ item.aiRationale }}</p>
          </div>
          <span>{{ item.score }}</span>
        </div>
        <div class="dev-meter" aria-hidden="true">
          <i v-for="(on, index) in blocks(item.score)" :key="index" :class="{ on }" />
        </div>
      </li>
      <li v-if="!items.length" class="dev-muted">Категорий нет. Добавьте экспертизу или пересчитайте по доказательствам.</li>
    </ul>
    <div v-if="editable" class="dev-actions">
      <button class="dev-btn" type="button" @click="store.refreshCategories()">Пересчитать по AI</button>
    </div>
    <form v-if="editable" class="dev-form" @submit.prevent="add">
      <input v-model="draft" class="dev-input" placeholder="Новая категория" style="grid-column: span 3">
      <button class="dev-btn" type="submit">Добавить вручную</button>
    </form>
  </section>
</template>
