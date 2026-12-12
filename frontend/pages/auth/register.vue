<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const route = useRoute()
const email = ref('')
const password = ref('')
const displayName = ref('')
const error = ref('')
const pending = ref(false)

onMounted(() => {
  const q = route.query.role
  if (q === 'entrepreneur' || q === 'developer') {
    auth.setRole(q)
  }
})

async function submit() {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Заполните email и пароль'
    return
  }
  if (password.value.length < 6) {
    error.value = 'Пароль не короче 6 символов'
    return
  }
  pending.value = true
  try {
    await auth.register(email.value, password.value, displayName.value)
    await navigateTo('/onboarding/role')
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : 'Не удалось зарегистрироваться'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <p class="reg-v2-kicker">Начало работы</p>
  <h1 class="reg-v2-title">Создайте<br />аккаунт</h1>
  <p class="reg-v2-lead">Зарегистрируйтесь, чтобы продолжить выбор роли и настройку профиля.</p>

  <form class="reg-v2-form" @submit.prevent="submit">
    <div class="reg-v2-field">
      <label>Имя</label>
      <input v-model="displayName" type="text" placeholder="Как к вам обращаться" />
    </div>
    <div class="reg-v2-field">
      <label>Email</label>
      <input v-model="email" type="email" required placeholder="you@company.ru" autocomplete="email" />
    </div>
    <div class="reg-v2-field">
      <label>Пароль</label>
      <input
        v-model="password"
        type="password"
        required
        minlength="6"
        placeholder="••••••••"
        autocomplete="new-password"
      />
    </div>
    <p v-if="error" class="reg-v2-error">{{ error }}</p>
    <div class="reg-v2-actions" style="margin-top: 8px">
      <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/auth/login">Уже есть аккаунт</NuxtLink>
      <button class="reg-v2-btn reg-v2-btn--primary" type="submit" :disabled="pending">
        {{ pending ? 'Создаём…' : 'ПРОДОЛЖИТЬ  →' }}
      </button>
    </div>
  </form>
</template>