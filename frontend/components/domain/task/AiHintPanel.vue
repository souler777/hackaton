<script setup lang="ts">
defineProps<{
  title?: string
  hints: string[]
  unrealistic?: boolean
}>()
</script>

<template>
  <aside class="ai-panel">
    <h4>{{ title || 'AI-помощник' }}</h4>
    <p v-if="unrealistic" class="badge badge--danger" style="margin-bottom: 12px">
      Вердикт: нереалистично
    </p>
    <ul>
      <li v-for="(h, i) in hints" :key="i">{{ h }}</li>
    </ul>
  </aside>
</template>
