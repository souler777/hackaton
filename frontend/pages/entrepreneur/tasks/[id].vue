<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
const route = useRoute()
</script>

<template>
  <div class="wireframe">
    <h1>Страница проблемы</h1>
    <p class="muted">id: {{ route.params.id }}</p>
    <p class="muted">
      Полное ТЗ + AI-замечания + статус матчинга. [Customer] Phase 1A.
    </p>
    <p>
      <NuxtLink to="/entrepreneur/developers">К разработчикам</NuxtLink>
    </p>
  </div>
</template>
