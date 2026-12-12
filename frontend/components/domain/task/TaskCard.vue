<script setup lang="ts">
import type { Task } from '~/types/models'

defineProps<{ task: Task }>()

const statusLabel: Record<string, string> = {
  draft: 'Черновик',
  published: 'Опубликовано',
  matching: 'Подбор',
  in_pilot: 'Пилот',
  done: 'Готово',
}
</script>

<template>
  <NuxtLink :to="`/entrepreneur/tasks/${task.id}`" class="task-card">
    <div class="row" style="justify-content: space-between; margin-bottom: 12px">
      <span class="badge">{{ statusLabel[task.status] || task.status }}</span>
      <span v-if="task.unrealistic" class="badge badge--warn">AI: риск</span>
    </div>
    <h3 style="margin: 0 0 8px; font-size: 1.25rem; letter-spacing: -0.03em">{{ task.title || 'Без названия' }}</h3>
    <p class="muted" style="margin: 0 0 12px">{{ task.pain || 'Боль не указана' }}</p>
    <div class="row">
      <span v-for="f in task.aiFlags.slice(0, 3)" :key="f" class="badge">{{ f }}</span>
    </div>
  </NuxtLink>
</template>
