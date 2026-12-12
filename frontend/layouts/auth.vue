<template>
  <div class="reg-v2">
    <header class="reg-v2-nav">
      <NuxtLink class="reg-v2-logo" to="/" aria-label="Ключ — на главную">
        <img src="/figma-icons/logo-mark.svg" alt="" width="20" height="20" />
        КЛЮЧ
      </NuxtLink>
      <span class="reg-v2-nav-label">{{ metaLabel }}</span>
      <div class="reg-v2-step-pill">{{ stepPadded }} / {{ totalPadded }}</div>
    </header>
    <div class="reg-v2-progress" aria-hidden="true">
      <span :style="{ width: `${progressPct}%` }" />
    </div>
    <div class="reg-v2-stack">
      <div class="reg-v2-panel">
        <slot />
      </div>
      <p class="reg-v2-meta">SYSTEM / RU—01     BUILD 24.05</p>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const auth = useAuthStore()

const isDeveloperFlow = computed(() => {
  if (auth.role === 'developer') return true
  return ['/onboarding/projects', '/onboarding/analyzing', '/onboarding/expertise'].includes(route.path)
})

const entrepreneurSteps: Record<string, number> = {
  '/auth/register': 1,
  '/auth/login': 1,
  '/onboarding/role': 1,
  '/onboarding/format': 2,
  '/onboarding/gosuslugi': 3,
  '/onboarding/done': 4,
}

const developerSteps: Record<string, number> = {
  '/auth/register': 1,
  '/auth/login': 1,
  '/onboarding/role': 1,
  '/onboarding/format': 2,
  '/onboarding/projects': 3,
  '/onboarding/analyzing': 4,
  '/onboarding/expertise': 5,
}

const total = computed(() => (isDeveloperFlow.value ? 5 : 4))

const step = computed(() => {
  const map = isDeveloperFlow.value ? developerSteps : entrepreneurSteps
  return map[route.path] ?? 1
})

const stepPadded = computed(() => String(step.value).padStart(2, '0'))
const totalPadded = computed(() => String(total.value).padStart(2, '0'))
const progressPct = computed(() => (step.value / total.value) * 100)

const metaLabel = computed(() =>
  route.path.startsWith('/auth/login') ? 'ВХОД' : 'РЕГИСТРАЦИЯ',
)
</script>