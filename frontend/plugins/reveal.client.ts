/**
 * v-reveal — fade/slide an element in when it enters the viewport.
 * v-reveal="2" delays it by 2 × 70ms, handy for staggered lists.
 */
export default defineNuxtPlugin((nuxtApp) => {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue
        e.target.classList.add('is-in')
        io.unobserve(e.target)
      }
    },
    { rootMargin: '0px 0px -8% 0px', threshold: 0.05 },
  )

  nuxtApp.vueApp.directive('reveal', {
    mounted(el: HTMLElement, binding) {
      if (reduce) return
      el.classList.add('reveal')
      const step = Number(binding.value) || 0
      if (step) el.style.setProperty('--reveal-delay', `${Math.min(step, 12) * 70}ms`)
      io.observe(el)
    },
    unmounted(el: HTMLElement) {
      io.unobserve(el)
    },
  })
})
