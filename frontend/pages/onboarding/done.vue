<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()

function enter() {
  navigateTo(auth.homePath)
}
</script>

<template>
  <div>
    <p class="eyebrow">Всё готово</p>
    <h1 class="display">Добро пожаловать в «Синтез»</h1>
    <p class="muted" style="max-width: 520px; line-height: 1.5">
      Профиль настроен
      <template v-if="auth.workFormat === 'company' && auth.companyVerified">
        · компания верифицирована
      </template>
      . Можно переходить в кабинет.
    </p>
    <div class="row" style="margin-top: 40px">
      <NuxtLink class="btn btn--ghost" to="/onboarding/format">← Назад</NuxtLink>
      <button class="btn" type="button" @click="enter">Войти в платформу →</button>
    </div>
  </div>
</template>
