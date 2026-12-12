<script setup lang="ts">
import type { StepMeta } from '~/mocks/ai'

const props = defineProps<{
  steps: StepMeta[]
  currentIndex: number
}>()

const emit = defineEmits<{
  select: [index: number]
}>()

function onSelect(index: number) {
  // allow going back to any previous/current step; future steps only if already visited via currentIndex
  if (index <= props.currentIndex) emit('select', index)
}
</script>

<template>
  <nav class="stepper" aria-label="Пути конструктора ТЗ">
    <button
      v-for="(s, i) in steps"
      :key="s.key"
      type="button"
      class="stepper__item"
      :class="{
        'stepper__item--active': i === currentIndex,
        'stepper__item--done': i < currentIndex,
        'stepper__item--todo': i > currentIndex,
      }"
      :disabled="i > currentIndex"
      @click="onSelect(i)"
    >
      <span class="stepper__num">{{ String(i + 1).padStart(2, '0') }}</span>
      <span class="stepper__label">{{ s.label }}</span>
    </button>
  </nav>
</template>

<style scoped>
.stepper {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  width: 100%;
  border: 1px solid #333;
  overflow: hidden;
}

.stepper__item {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  min-height: 63px;
  padding: 12px 15px;
  border: 0;
  border-right: 1px solid #333;
  background: transparent;
  color: #f5f5f2;
  text-align: left;
  cursor: pointer;
}

.stepper__item:last-child {
  border-right: 0;
}

.stepper__item--active {
  background: #f5f5f2;
  color: #111;
}

.stepper__item--todo {
  color: #a3a3a0;
  cursor: not-allowed;
}

.stepper__item--done:hover {
  background: #1a1a1a;
}

.stepper__num {
  font-size: 10px;
  font-weight: 700;
}

.stepper__label {
  font-size: 10px;
  font-weight: 400;
}

@media (max-width: 800px) {
  .stepper {
    grid-template-columns: 1fr;
  }
  .stepper__item {
    border-right: 0;
    border-bottom: 1px solid #333;
  }
}
</style>
