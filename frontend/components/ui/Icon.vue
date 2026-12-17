<script setup lang="ts">
/** Stroke icons (24×24 grid, currentColor). */
const props = withDefaults(defineProps<{ name: string; size?: number | string }>(), { size: 20 })

const PATHS: Record<string, string> = {
  arrow: 'M5 12h14M13 6l6 6-6 6',
  'arrow-left': 'M19 12H5M11 6l-6 6 6 6',
  'arrow-up-right': 'M7 17 17 7M8 7h9v9',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  confirmed: 'M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16M8.4 12.2 11 14.8 15.6 9.6',
  plus: 'M12 5v14M5 12h14',
  close: 'M6 6l12 12M18 6L6 18',
  keyline: 'M14.5 9.5a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM13.4 12.4 20 19M17 16l2-2M15 14l1.5-1.5',
  chart: 'M4 20h16M7 16v-5M12 16V6M17 16v-8',
  code: 'M9 8 5 12l4 4M15 8l4 4-4 4M13.5 6.5l-3 11',
  files: 'M6 9.2h7.2A1.8 1.8 0 0 1 15 11v7.2A1.8 1.8 0 0 1 13.2 20H6a1.8 1.8 0 0 1-1.8-1.8V11A1.8 1.8 0 0 1 6 9.2ZM10 6h7.2A1.8 1.8 0 0 1 19 7.8V15a1.8 1.8 0 0 1-1.8 1.8H10A1.8 1.8 0 0 1 8.2 15V7.8A1.8 1.8 0 0 1 10 6ZM11.2 10h4.2M11.2 12.6h4.2M11.2 15.2h4.2',
  grid: 'M5.5 4H6.5A2 2 0 0 1 8.5 6V9.5A2 2 0 0 1 6.5 11.5H5.5A2 2 0 0 1 3.5 9.5V6A2 2 0 0 1 5.5 4ZM5.5 13.5H6.5A2 2 0 0 1 8.5 15.5V19A2 2 0 0 1 6.5 21H5.5A2 2 0 0 1 3.5 19V15.5A2 2 0 0 1 5.5 13.5ZM13 4H18.5A2 2 0 0 1 20.5 6V9.5A2 2 0 0 1 18.5 11.5H13A2 2 0 0 1 11 9.5V6A2 2 0 0 1 13 4ZM13 13.5H18.5A2 2 0 0 1 20.5 15.5V19A2 2 0 0 1 18.5 21H13A2 2 0 0 1 11 19V15.5A2 2 0 0 1 13 13.5Z',
  bell: 'M6 16V11a6 6 0 1 1 12 0v5l1.5 2h-15L6 16ZM10 20.5a2 2 0 0 0 4 0',
  spark: 'M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18',
  upload: 'M12 16V4M7 9l5-5 5 5M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
  github:
    'M9 19c-4 1.5-4-2-6-2.5M15 21v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.3 4.3 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12 12 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.3 4.3 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21',
  lock: 'M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3',
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4.5 20a7.5 7.5 0 0 1 15 0',
  clock: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 7v5l3 2',
  bolt: 'M13 3 5 14h6l-1 7 8-11h-6l1-7Z',
  doc: 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6',
  mail: 'M4 6h16v12H4zM4 7l8 6 8-6',
  swap: 'M7 7h12l-3-3M17 17H5l3 3',
  flag: 'M5 21V4M5 4h11l-2 4 2 4H5',
  target: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM12 12h.01',
  logout: 'M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10',
  pulse: 'M3 12h4l3-7 4 14 3-7h4',
  shield: 'M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3ZM9 12l2 2 4-4',
  snow: 'M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9',
  chat: 'M4 5h16v11H9l-5 4V5Z',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM20 20l-4-4',
}

const d = computed(() => PATHS[props.name] || PATHS.spark)
const keyPx = computed(() => {
  const n = typeof props.size === 'number' ? props.size : parseFloat(String(props.size))
  return Number.isFinite(n) ? n : 20
})
const keyGlow = computed(() => {
  const blur = Math.min(4, Math.max(1, Math.round(keyPx.value * 0.03)))
  const wide = Math.min(10, Math.max(2, Math.round(keyPx.value * 0.08)))
  return `drop-shadow(0 0 ${blur}px rgba(150, 210, 255, 0.5)) drop-shadow(0 0 ${wide}px rgba(120, 196, 255, 0.28))`
})
</script>

<template>
  <span
    v-if="name === 'key'"
    class="ico-key"
    :style="{ width: `${keyPx}px`, height: `${keyPx}px` }"
  >
    <img src="/key-mark.png" alt="" :style="{ filter: keyGlow }" />
  </span>
  <svg
    v-else
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path :d="d" />
  </svg>
</template>

<style scoped>
.ico-key {
  display: inline-grid;
  flex: none;
  place-items: center;
  vertical-align: middle;
}

.ico-key img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
</style>
