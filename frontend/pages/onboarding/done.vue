<script setup lang="ts">
definePageMeta({ layout: 'auth' })
useHead({ title: 'Всё готово — Ключ' })

const auth = useAuthStore()
const dev = useDeveloperStore()
const loading = ref(false)

const isDev = computed(() => auth.role === 'developer')

onMounted(async () => {
  if (!auth.onboardingDone) return navigateTo(auth.nextOnboardingStep, { replace: true })
  if (!isDev.value) return
  loading.value = true
  try {
    // the code review worker recomputes expertise itself — a second recompute here raced with it
    await dev.fetchMe()
  } finally {
    loading.value = false
  }
})

const sorted = computed(() => [...dev.categories].sort((a, b) => b.score - a.score))
const back = computed(() => {
  if (isDev.value) return '/onboarding/skills'
  return auth.workFormat === 'company' ? '/onboarding/gosuslugi' : '/onboarding/format'
})
</script>

<template>
  <div v-if="isDev">
    <div class="done-head">
      <div>
        <p class="eyebrow">AI / Профиль экспертизы</p>
        <h1 class="display display--md title-in"><span><span>Компетенции</span></span><span><span>подтверждены.</span></span></h1>
      </div>
      <UiStatTile :value="dev.avgScore" label="Общий индекс" tone="dark" />
    </div>

    <div style="margin-top: 24px">
      <UiSkeleton v-if="loading" :rows="3" :height="66" />
      <DomainCompetenceList v-else-if="sorted.length" :items="sorted" />
      <UiEmpty v-else title="Пока без категорий" text="Добавьте проект или репозиторий — AI сопоставит их с компетенциями." icon="spark" />
    </div>

    <div class="row row--end" style="margin-top: 24px">
      <NuxtLink :to="back" class="btn btn--grey">← Назад</NuxtLink>
      <NuxtLink :to="auth.homePath" class="btn">Войти в платформу <UiIcon name="arrow" :size="16" class="arrow" /></NuxtLink>
    </div>
  </div>

  <div v-else>
    <span class="done-check"><UiIcon name="check" :size="26" /></span>
    <p class="eyebrow">Всё готово</p>
    <h1 class="display title-in"><span><span>Добро пожаловать</span></span><span><span>в «Ключ»</span></span></h1>
    <p class="lead">
      {{ auth.workFormat === 'company' && auth.companyVerified ? 'Компания подтверждена. Можно начинать.' : 'Профиль настроен. Можно начинать.' }}
    </p>
    <div class="row row--end" style="margin-top: 28px">
      <NuxtLink :to="back" class="btn btn--grey">← Назад</NuxtLink>
      <NuxtLink :to="auth.homePath" class="btn">Войти в платформу <UiIcon name="arrow" :size="16" class="arrow" /></NuxtLink>
    </div>
  </div>
</template>

<style scoped>
.done-head {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 200px;
  gap: 20px;
  align-items: start;
}

.done-check {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  margin-bottom: 18px;
  border: 2px solid var(--accent);
  border-radius: 50%;
  color: var(--accent);
  animation: pop 0.6s var(--ease) both;
}

@keyframes pop {
  from {
    transform: scale(0.3);
    opacity: 0;
  }
}

@media (max-width: 760px) {
  .done-head {
    grid-template-columns: 1fr;
  }
}
</style>
