<script setup lang="ts">
definePageMeta({ layout: 'auth' })
</script>

<template>
  <div class="wireframe">
    <h1>Кто вы?</h1>
    <p class="muted">Я предприниматель / я разработчик. [Customer] Phase 1A.</p>
    <p>
      <NuxtLink to="/onboarding/format">Предприниматель</NuxtLink>
      ·
      <NuxtLink to="/onboarding/format">Разработчик</NuxtLink>
    </p>
  </div>
</template>
