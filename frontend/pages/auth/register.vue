<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const email = ref('')
const password = ref('')
const displayName = ref('')
const error = ref('')

function submit() {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Заполните email и пароль'
    return
  }
  auth.register(email.value, password.value, displayName.value)
  navigateTo('/onboarding/role')
}
</script>

<template>
  <div>
    <p class="eyebrow">Начало работы</p>
    <h1 class="display">Создайте аккаунт</h1>
    <form class="panel" style="max-width: 480px" @submit.prevent="submit">
      <div class="field">
        <label>Имя</label>
        <input v-model="displayName" type="text" placeholder="Как к вам обращаться" />
      </div>
      <div class="field">
        <label>Email</label>
        <input v-model="email" type="email" required placeholder="you@company.ru" />
      </div>
      <div class="field">
        <label>Пароль</label>
        <input v-model="password" type="password" required placeholder="••••••••" />
      </div>
      <p v-if="error" class="badge badge--danger">{{ error }}</p>
      <div class="row row--end">
        <NuxtLink class="btn btn--ghost" to="/auth/login">Уже есть аккаунт</NuxtLink>
        <button class="btn" type="submit">Продолжить →</button>
      </div>
    </form>
  </div>
</template>
