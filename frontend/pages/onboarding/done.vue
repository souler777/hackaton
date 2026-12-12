<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()

function enter() {
  navigateTo(auth.homePath)
}
</script>

<template>
  <img class="reg-v2-done-icon" src="/figma-icons/circle-check.svg" alt="" />
  <p class="reg-v2-kicker">ВСЁ ГОТОВО</p>
  <h1 class="reg-v2-title">Добро пожаловать<br />в «Ключ»</h1>
  <p class="reg-v2-lead">
    {{
      auth.workFormat === 'company'
        ? 'Компания подтверждена. Можно начинать.'
        : 'Профиль настроен. Можно начинать.'
    }}
  </p>

  <div class="reg-v2-actions">
    <NuxtLink
      class="reg-v2-btn reg-v2-btn--ghost"
      :to="auth.workFormat === 'company' ? '/onboarding/gosuslugi' : '/onboarding/format'"
    >
      ← НАЗАД
    </NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" @click="enter">
      ВОЙТИ В ПЛАТФОРМУ  →
    </button>
  </div>
</template>