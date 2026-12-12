<script setup lang="ts">
import type { CodeReview } from '~/types/models'

/** Three-stage progress of an AI code review (Figma «Проверяем компетенции»). */
const props = defineProps<{ review: CodeReview | null }>()

const STAGES = [
  { title: 'Изучаем материалы', text: 'Скачиваем код и считаем факты: языки, тесты, зависимости.' },
  { title: 'Сверяем технологии и итоги', text: 'Модели читают ключевые файлы и ищут проблемы.' },
  { title: 'Составляем профиль', text: 'Сервер ставит оценки по фактам и обновляет компетенции.' },
]

const current = computed(() => {
  const s = props.review?.status
  if (s === 'done') return 3
  if (s === 'reviewing') return 2
  if (s === 'analyzing') return 1
  return 0
})

function state(i: number) {
  if (props.review?.status === 'failed') return i < current.value ? 'done' : i === current.value ? 'failed' : 'todo'
  if (i < current.value) return 'done'
  if (i === current.value) return 'active'
  return 'todo'
}
</script>

<template>
  <div class="rp">
    <div class="bar" style="margin-bottom: 18px"><span :style="{ width: `${review?.progress ?? 4}%` }" /></div>
    <div
      v-for="(s, i) in STAGES"
      :key="s.title"
      class="rp__row"
      :class="`is-${state(i)}`"
    >
      <span class="rp__num">{{ String(i + 1).padStart(2, '0') }}</span>
      <div style="flex: 1">
        <strong>{{ s.title }}</strong>
        <p class="small muted" style="margin: 2px 0 0">{{ state(i) === 'active' && review?.stage ? review.stage : s.text }}</p>
      </div>
      <span class="pill" :class="{ 'pill--accent': state(i) === 'done', 'pill--solid': state(i) === 'active', 'pill--danger': state(i) === 'failed' }">
        <template v-if="state(i) === 'done'">✓ Готово</template>
        <template v-else-if="state(i) === 'active'"><span class="dot dot--live" /> В процессе</template>
        <template v-else-if="state(i) === 'failed'">Ошибка</template>
        <template v-else>Ожидает</template>
      </span>
    </div>
  </div>
</template>

<style scoped>
.rp {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rp__row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 18px;
  border: 1px solid transparent;
  border-radius: 16px;
  background: var(--surface-2);
  transition:
    background-color 0.4s var(--ease),
    border-color 0.4s;
}

.rp__row.is-active {
  border-color: #b9ccf8;
  background: var(--accent-soft);
}

.rp__row.is-todo {
  opacity: 0.6;
}

.rp__num {
  display: grid;
  place-items: center;
  flex: none;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: #fff;
  color: var(--accent);
  font-weight: 800;
  transition: all 0.4s var(--ease);
}

.rp__row.is-active .rp__num {
  background: var(--accent);
  color: #fff;
}
</style>
