<template>
  <div class="auth-shell">
    <header class="auth-top">
      <NuxtLink to="/" class="app-header__brand">
        <img src="~/assets/brand/key-mark.svg" alt="" width="36" height="36" />
        синтез
      </NuxtLink>
      <div class="auth-top__meta">
        <span>{{ metaLabel }}</span>
        <strong>{{ String(step).padStart(2, '0') }}</strong>
        <span class="muted">/ {{ String(total).padStart(2, '0') }}</span>
      </div>
    </header>
    <div class="progress"><span :style="{ width: `${(step / total) * 100}%` }" /></div>
    <main class="auth-main">
      <slot />
    </main>
    <p class="sys-footer">SYSTEM / RU—01<br />BUILD 24.05</p>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const step = computed(() => {
  const map: Record<string, number> = {
    '/auth/register': 1,
    '/auth/login': 1,
    '/onboarding/role': 1,
    '/onboarding/format': 2,
    '/onboarding/gosuslugi': 3,
    '/onboarding/done': 4,
  }
  return map[route.path] || 1
})
const total = 4
const metaLabel = computed(() =>
  route.path.startsWith('/auth/login') ? 'ВХОД' : 'РЕГИСТРАЦИЯ',
)
</script>

<style scoped>
.auth-shell {
  min-height: 100vh;
  padding: 0 38px 40px;
}
.auth-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 110px;
}
.auth-top__meta {
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--color-muted);
}
.auth-top__meta strong {
  font-size: 20px;
  color: var(--color-fg);
}
.auth-main {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 24px;
}
</style>
