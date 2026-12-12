<script setup lang="ts">
/** Live countdown to `to`: big days + HH:MM:SS (Figma key card «18 дней 06:42:18»). */
const props = defineProps<{ to: string; compact?: boolean }>()

const now = ref(Date.now())
let t: ReturnType<typeof setInterval> | null = null
onMounted(() => {
  t = setInterval(() => (now.value = Date.now()), 1000)
})
onBeforeUnmount(() => {
  if (t) clearInterval(t)
})

const left = computed(() => Math.max(0, new Date(props.to).getTime() - now.value))
const days = computed(() => Math.floor(left.value / 86400000))
const clock = computed(() => {
  const s = Math.floor(left.value / 1000) % 86400
  const hh = String(Math.floor(s / 3600)).padStart(2, '0')
  const mm = String(Math.floor((s % 3600) / 60)).padStart(2, '0')
  const ss = String(s % 60).padStart(2, '0')
  return `${hh}:${mm}:${ss}`
})
</script>

<template>
  <div class="cd" :class="{ 'cd--compact': compact }">
    <span class="cd__days num">{{ days }}</span>
    <span class="caps">{{ plural(days, ['день', 'дня', 'дней']) }}</span>
    <span class="cd__clock num">{{ clock }}</span>
  </div>
</template>

<style scoped>
.cd {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.cd__days {
  font-size: clamp(54px, 6vw, 80px);
  font-weight: 500;
  line-height: 0.9;
}

.cd__clock {
  margin-top: 10px;
  font-size: 24px;
  font-weight: 500;
}

.cd--compact .cd__days {
  font-size: 44px;
}

.cd--compact .cd__clock {
  font-size: 18px;
  margin-top: 4px;
}
</style>
