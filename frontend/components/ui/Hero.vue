<script setup lang="ts">
/**
 * Page title card from the Figma screens: eyebrow, huge title (lines slide up), subtitle.
 * `title` lines are split by "\n"; `accent` makes the given line blue.
 */
const props = withDefaults(
  defineProps<{
    title: string
    eyebrow?: string
    eyebrowAccent?: boolean
    sub?: string
    icon?: string
    accent?: number
    tone?: 'light' | 'dark'
    size?: 'lg' | 'md'
  }>(),
  { tone: 'light', size: 'lg' },
)

const lines = computed(() => props.title.split('\n'))
</script>

<template>
  <section class="card card--hero hero" :class="{ 'card--dark': tone === 'dark' }">
    <div class="card__top">
      <p v-if="eyebrow" class="eyebrow" :class="{ 'eyebrow--accent': eyebrowAccent }">{{ eyebrow }}</p>
      <span v-if="icon" class="card__icon"><UiIcon :name="icon" :size="22" /></span>
    </div>
    <h1 class="display title-in" :class="{ 'display--md': size === 'md' }">
      <span v-for="(line, i) in lines" :key="i">
        <span :class="{ accent: accent === i }">{{ line }}</span>
      </span>
    </h1>
    <p v-if="sub" class="lead">{{ sub }}</p>
    <slot />
  </section>
</template>

<style scoped>
.hero .card__top {
  min-height: 22px;
}
</style>
