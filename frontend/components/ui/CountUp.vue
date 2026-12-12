<script setup lang="ts">
/** Animated number: eases from the previous value to `value` once it is on screen. */
const props = withDefaults(defineProps<{ value: number; duration?: number; decimals?: number }>(), {
  duration: 1100,
  decimals: 0,
})

const el = ref<HTMLElement | null>(null)
const shown = ref(0)
let from = 0
let raf = 0
let seen = false
let io: IntersectionObserver | null = null

function run(to: number) {
  cancelAnimationFrame(raf)
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    shown.value = to
    from = to
    return
  }
  const start = performance.now()
  const base = from
  const tick = (now: number) => {
    const t = Math.min(1, (now - start) / props.duration)
    shown.value = base + (to - base) * (1 - Math.pow(1 - t, 4))
    if (t < 1) raf = requestAnimationFrame(tick)
    else from = to
  }
  raf = requestAnimationFrame(tick)
}

onMounted(() => {
  io = new IntersectionObserver((entries) => {
    if (entries.some((e) => e.isIntersecting)) {
      seen = true
      run(props.value)
      io?.disconnect()
    }
  })
  if (el.value) io.observe(el.value)
})

watch(
  () => props.value,
  (v) => {
    if (seen) run(v)
  },
)

onBeforeUnmount(() => {
  cancelAnimationFrame(raf)
  io?.disconnect()
})

const text = computed(() =>
  shown.value.toLocaleString('ru-RU', {
    minimumFractionDigits: props.decimals,
    maximumFractionDigits: props.decimals,
  }),
)
</script>

<template>
  <span ref="el" class="num">{{ text }}</span>
</template>
