<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    to?: string
  }>(),
  { to: '/' },
)
</script>

<template>
  <NuxtLink :to="props.to" class="logo" aria-label="Ключ — на главную">
    <span class="logo-mark" aria-hidden="true">
      <i /><i /><i /><i />
    </span>
    <span>КЛЮЧ</span>
  </NuxtLink>
</template>
