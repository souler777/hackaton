<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
</script>

<template>
  <div class="wireframe">
    <h1>Мои задачи</h1>
    <p class="muted">
      Карточки проблем: статус, pain, AI-флаги, статус подбора. [Customer] Phase 1A.
    </p>
    <p>
      <NuxtLink to="/entrepreneur/tasks/new">Создать задачу</NuxtLink>
      ·
      <NuxtLink to="/entrepreneur/tasks/demo">Пример страницы проблемы</NuxtLink>
    </p>
  </div>
</template>
