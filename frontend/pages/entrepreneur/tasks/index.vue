<script setup lang="ts">
import TaskCard from '~/components/domain/task/TaskCard.vue'

definePageMeta({ layout: 'entrepreneur' })

const tasks = useTasksStore()
</script>

<template>
  <div>
    <div class="row" style="justify-content: space-between; margin-bottom: 24px">
      <div>
        <p class="eyebrow">Кабинет</p>
        <h1 class="display" style="margin-bottom: 0">Мои задачи</h1>
      </div>
      <NuxtLink class="btn" to="/entrepreneur/tasks/new">Новая задача →</NuxtLink>
    </div>

    <div class="stack">
      <TaskCard v-for="t in tasks.forEntrepreneur" :key="t.id" :task="t" />
      <p v-if="!tasks.forEntrepreneur.length" class="muted">Пока нет задач — создайте первую.</p>
    </div>
  </div>
</template>
