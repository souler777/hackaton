<template>
  <div>
    <p class="eyebrow">Платформа «Синтез»</p>
    <h1 class="display">Боль → задача → пилот → ключ</h1>
    <p class="muted" style="max-width: 520px; line-height: 1.5">
      Предприниматель формулирует KPI. Разработчик доказывает эффект. Один ключ на боль.
    </p>
    <div class="row" style="margin-top: 32px">
      <NuxtLink class="btn" to="/auth/register">Регистрация</NuxtLink>
      <NuxtLink class="btn btn--ghost" to="/auth/login">Вход</NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
const auth = useAuthStore()
onMounted(() => {
  if (auth.isAuthenticated && auth.onboardingDone) {
    navigateTo(auth.homePath)
  }
})
</script>
