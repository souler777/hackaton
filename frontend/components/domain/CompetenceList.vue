<script setup lang="ts">
import type { ExpertiseCategory } from '~/types/models'

/** Competence rows from the Figma file: number, name, evidence line, level, blue squares, score. */
defineProps<{ items: ExpertiseCategory[] }>()

function levelFor(score: number) {
  if (score >= 90) return 'Эксперт'
  if (score >= 75) return 'Продвинутый'
  if (score >= 50) return 'Средний'
  return 'Начальный'
}

function evidence(c: ExpertiseCategory) {
  const n = c.evidenceIds.length
  return `${n} ${plural(n, ['доказательство', 'доказательства', 'доказательств'])}`
}
</script>

<template>
  <div class="cl">
    <div v-for="(c, i) in items" :key="c.id" v-reveal="i" class="cl__row">
      <span class="cl__n">{{ String(i + 1).padStart(2, '0') }}</span>
      <div class="cl__name">
        <strong>{{ c.name }}</strong>
        <p class="small muted" :title="c.aiRationale">{{ evidence(c) }} · {{ VERDICT[c.verdict] }}</p>
      </div>
      <span class="caps cl__lvl">{{ levelFor(c.score) }}</span>
      <UiSeg :value="c.score" />
      <span class="cl__score num"><UiCountUp :value="Math.round(c.score)" /></span>
    </div>
  </div>
</template>

<style scoped>
.cl {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.cl__row {
  display: grid;
  grid-template-columns: 26px minmax(0, 1fr) 120px auto 64px;
  align-items: center;
  gap: 14px;
  padding: 14px 18px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: #fff;
  transition:
    border-color 0.25s,
    transform 0.3s var(--ease);
}

.cl__row:hover {
  border-color: var(--frame);
  transform: translateX(4px);
}

.cl__n {
  color: var(--accent);
  font-size: 12px;
  font-weight: 800;
}

.cl__name strong {
  font-family: var(--font-display);
  font-size: clamp(15px, 1.6vw, 20px);
  font-weight: 600;
  letter-spacing: -0.04em;
}

.cl__name p {
  margin: 2px 0 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.cl__lvl {
  text-align: right;
}

.cl__score {
  color: var(--accent);
  font-size: 34px;
  font-weight: 500;
  text-align: right;
}

@media (max-width: 760px) {
  .cl__row {
    grid-template-columns: 22px minmax(0, 1fr) 54px;
  }
  .cl__lvl {
    display: none;
  }
  .cl__row :deep(.seg) {
    grid-column: 2 / 3;
  }
}
</style>
