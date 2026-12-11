<script setup lang="ts">
definePageMeta({ layout: 'default' })
const route = useRoute()
</script>

<template>
  <div class="wireframe">
    <h1>Публичный профиль разработчика</h1>
    <p class="muted">id: {{ route.params.id }}</p>
    <p class="muted">
      То, что видит заказчик: категории, кейсы, ключи (если есть). [Dev] Phase 1B.
    </p>
    <p>
      <NuxtLink to="/entrepreneur/developers">← к списку у заказчика</NuxtLink>
    </p>
  </div>
</template>
