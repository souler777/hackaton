<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const progress = ref(68)

let timer: ReturnType<typeof setInterval> | null = null

onMounted(() => {
  if (!auth.isDeveloper) {
    navigateTo('/onboarding/role')
    return
  }
  timer = setInterval(() => {
    progress.value = Math.min(100, progress.value + 8)
    if (progress.value >= 100 && timer) {
      clearInterval(timer)
      timer = null
    }
  }, 450)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

function continueNext() {
  navigateTo('/onboarding/expertise')
}
</script>

<template>
  <div class="reg-v2-analyze">
    <div class="reg-v2-ai-mark" aria-hidden="true">
      <i class="reg-v2-ai-diamond" />
    </div>
    <div class="reg-v2-analyze-body">
      <img class="reg-v2-analyze-folder" src="/figma-icons/folder-open.svg" alt="" />
      <p class="reg-v2-kicker">AI / АНАЛИЗ</p>
      <h1 class="reg-v2-title">Проверяем<br />компетенции</h1>
      <div class="reg-v2-analyze-bar">
        <span :style="{ width: `${progress}%` }" />
      </div>

      <div class="reg-v2-step-row">
        <span class="num">01</span>
        <p>Изучаем материалы</p>
        <span class="reg-v2-badge reg-v2-badge--ok">ГОТОВО</span>
      </div>
      <div class="reg-v2-step-row">
        <span class="num">02</span>
        <p>Сверяем технологии и итоги</p>
        <span class="reg-v2-badge reg-v2-badge--ok">ГОТОВО</span>
      </div>
      <div class="reg-v2-step-row">
        <span class="num">03</span>
        <p>Составляем профиль</p>
        <span class="reg-v2-badge reg-v2-badge--pending">В ПРОЦЕССЕ</span>
      </div>
    </div>
  </div>

  <div class="reg-v2-actions">
    <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/onboarding/projects">← НАЗАД</NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="progress < 100" @click="continueNext">
      ПРОДОЛЖИТЬ  →
    </button>
  </div>
</template>