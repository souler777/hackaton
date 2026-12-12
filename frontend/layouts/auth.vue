<script setup lang="ts">
const route = useRoute()
const auth = useAuthStore()

const isDev = computed(() => (auth.pendingRole || auth.role) === 'developer')

/** developer onboarding has two extra steps: proofs upload and AI code review */
const steps = computed(() => {
  const company = auth.workFormat === 'company' || route.path === '/onboarding/gosuslugi'
  const list = ['/onboarding/role', '/onboarding/format']
  if (!isDev.value || company) list.push('/onboarding/gosuslugi')
  if (isDev.value) list.push('/onboarding/skills', '/onboarding/review')
  list.push('/onboarding/done')
  return list
})

const isAuthPage = computed(() => route.path.startsWith('/auth'))
const step = computed(() => {
  const i = steps.value.indexOf(route.path)
  return i >= 0 ? i + 1 : 1
})
const total = computed(() => steps.value.length)
const label = computed(() => {
  if (route.path.startsWith('/auth/login') || route.path.startsWith('/auth/magic')) return 'Вход'
  return 'Регистрация'
})
const progress = computed(() => (isAuthPage.value ? 8 : (step.value / total.value) * 100))
</script>

<template>
  <div class="ob container">
    <header class="ob__top">
      <UiLogo to="/" />
      <span class="ob__label">{{ label }}</span>
      <Transition name="fade" mode="out-in">
        <span v-if="!isAuthPage" :key="step" class="ob__step">
          {{ String(step).padStart(2, '0') }} / {{ String(total).padStart(2, '0') }}
        </span>
        <NuxtLink v-else to="/" class="ob__step ob__step--link">На главную</NuxtLink>
      </Transition>
    </header>
    <div class="ob__progress"><span :style="{ width: `${progress}%` }" /></div>

    <main class="ob__card">
      <slot />
    </main>

    <p class="ob__sys">SYSTEM / RU—01 &nbsp;&nbsp; BUILD 24.05</p>
  </div>
</template>

<style scoped>
.ob {
  min-height: 100vh;
  padding-top: 18px;
  padding-bottom: 24px;
}

.ob__top {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 12px;
  min-height: 56px;
  padding: 6px 8px 6px 24px;
  border: 1px solid var(--frame);
  border-radius: var(--pill);
  background: #fff;
  animation: rise 0.6s var(--ease) both;
}

.ob__label {
  color: var(--ink-2);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.ob__step {
  justify-self: end;
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0 16px;
  border-radius: var(--pill);
  background: var(--dark);
  color: #fff;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.ob__step--link {
  background: var(--surface-2);
  color: var(--ink);
}

.ob__progress {
  height: 4px;
  margin: 16px 0;
  border-radius: 4px;
  background: var(--surface-3);
  overflow: hidden;
}

.ob__progress span {
  display: block;
  height: 100%;
  background: var(--accent);
  transition: width 0.8s var(--ease);
}

.ob__card {
  min-height: min(720px, calc(100vh - 170px));
  padding: clamp(22px, 4vw, 50px);
  border: 1px solid var(--frame);
  border-radius: var(--r-lg);
  background: #fff;
}

.ob__sys {
  margin: 14px 0 0;
  color: var(--ink-2);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

@media (max-width: 560px) {
  .ob__top {
    grid-template-columns: 1fr auto;
    padding-left: 16px;
  }
  .ob__label {
    display: none;
  }
}
</style>
