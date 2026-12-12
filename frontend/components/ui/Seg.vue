<script setup lang="ts">
/** Segmented meter: 10 squares, value 0–100. */
const props = withDefaults(defineProps<{ value: number; count?: number }>(), { count: 10 })
const on = computed(() => Math.round((Math.max(0, Math.min(100, props.value)) / 100) * props.count))
</script>

<template>
  <span class="seg" role="meter" :aria-valuenow="value" aria-valuemin="0" aria-valuemax="100">
    <i v-for="i in count" :key="i" :class="{ on: i <= on }" :style="{ animationDelay: `${i * 40}ms` }" />
  </span>
</template>
