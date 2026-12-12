<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const email = ref('')
const password = ref('')
const error = ref('')

function submit() {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Заполните email и пароль'
    return
  }
  auth.login(email.value, password.value)
  if (!auth.role) {
    navigateTo('/onboarding/role')
    return
  }
  if (auth.workFormat === 'company' && !auth.companyVerified) {
    navigateTo('/onboarding/gosuslugi')
    return
  }
  navigateTo(auth.homePath)
}
</script>

<template>
  <div>
    <p class="eyebrow">Вход</p>
    <h1 class="display">С возвращением</h1>
    <form class="panel" style="max-width: 480px" @submit.prevent="submit">
      <div class="field">
        <label>Email</label>
        <input v-model="email" type="email" required />
      </div>
      <div class="field">
        <label>Пароль</label>
        <input v-model="password" type="password" required />
      </div>
      <p v-if="error" class="badge badge--danger">{{ error }}</p>
      <div class="row row--end">
        <NuxtLink class="btn btn--ghost" to="/auth/register">Регистрация</NuxtLink>
        <button class="btn" type="submit">Войти →</button>
      </div>
    </form>
  </div>
</template>
