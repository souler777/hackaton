<script setup lang="ts">
defineProps<{ title: string; text?: string; icon?: string }>()
</script>

<template>
  <div class="empty">
    <span v-if="icon" class="empty__icon"><UiIcon :name="icon" :size="22" /></span>
    <strong>{{ title }}</strong>
    <p v-if="text" style="margin: 0">{{ text }}</p>
    <div v-if="$slots.default" class="row" style="justify-content: center; margin-top: 18px">
      <slot />
    </div>
  </div>
</template>

<style scoped>
.empty__icon {
  display: inline-grid;
  place-items: center;
  width: 48px;
  height: 48px;
  margin-bottom: 14px;
  border-radius: 14px;
  background: var(--surface-2);
  color: var(--ink);
}
</style>
