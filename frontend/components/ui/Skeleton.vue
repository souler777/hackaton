<script setup lang="ts">
withDefaults(defineProps<{ rows?: number; height?: number }>(), { rows: 3, height: 96 })
</script>

<template>
  <div class="stack" aria-busy="true" aria-label="Загрузка">
    <div v-for="i in rows" :key="i" class="skeleton" :style="{ height: `${height}px` }" />
  </div>
</template>
