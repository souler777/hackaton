<script setup lang="ts">
/** Big-number tile (Figma: «82 общий индекс», «92 / 100 качество ТЗ», «−17%»). */
withDefaults(
  defineProps<{
    value: number | null
    label: string
    tone?: 'blue' | 'dark' | 'light'
    prefix?: string
    suffix?: string
    eyebrow?: string
    icon?: string
  }>(),
  { tone: 'blue' },
)
</script>

<template>
  <section class="card tile stat" :class="{ 'card--blue': tone === 'blue', 'card--dark': tone === 'dark' }">
    <div v-if="eyebrow || icon" class="card__top">
      <p class="eyebrow">{{ eyebrow }}</p>
      <span v-if="icon" class="card__icon"><UiIcon :name="icon" :size="20" /></span>
    </div>
    <span class="big-num">
      <template v-if="value === null">—</template>
      <template v-else>{{ prefix }}<UiCountUp :value="value" />{{ suffix }}</template>
    </span>
    <div class="stat__label">
      <slot>{{ label }}</slot>
    </div>
  </section>
</template>

<style scoped>
.stat {
  gap: 18px;
  min-height: 180px;
  container-type: inline-size;
}

.stat .big-num {
  font-size: clamp(40px, 34cqi, 92px);
  white-space: nowrap;
}

.stat__label {
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  line-height: 1.3;
}
</style>
