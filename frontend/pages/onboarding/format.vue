<script setup lang="ts">
definePageMeta({ layout: 'auth' })
</script>

<template>
  <div class="wireframe">
    <h1>Формат работы</h1>
    <p class="muted">Соло или есть компания. [Customer] Phase 1A.</p>
    <p>
      <NuxtLink to="/entrepreneur/tasks">Соло → кабинет</NuxtLink>
      ·
      <NuxtLink to="/onboarding/gosuslugi">Есть компания → Госуслуги</NuxtLink>
    </p>
  </div>
</template>
