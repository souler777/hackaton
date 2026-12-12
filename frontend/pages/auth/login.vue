<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const email = ref('')
const password = ref('')
const error = ref('')
const pending = ref(false)

function resumeOnboarding() {
  if (!auth.role) return '/onboarding/role'
  if (!auth.workFormat) return '/onboarding/format'
  if (auth.isDeveloper) {
    return '/onboarding/projects'
  }
  if (auth.workFormat === 'company' && !auth.companyVerified) {
    return '/onboarding/gosuslugi'
  }
  if (!auth.onboardingDone) return '/onboarding/done'
  return auth.homePath
}

async function submit() {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'Заполните email и пароль'
    return
  }
  pending.value = true
  try {
    await auth.login(email.value, password.value)
    if (!auth.onboardingDone) {
      await navigateTo(resumeOnboarding())
      return
    }
    await navigateTo(auth.homePath)
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : 'Не удалось войти'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <p class="reg-v2-kicker">Вход</p>
  <h1 class="reg-v2-title">С<br />возвращением</h1>

  <form class="reg-v2-form" @submit.prevent="submit">
    <div class="reg-v2-field">
      <label>Email</label>
      <input v-model="email" type="email" required autocomplete="email" />
    </div>
    <div class="reg-v2-field">
      <label>Пароль</label>
      <input v-model="password" type="password" required autocomplete="current-password" />
    </div>
    <p v-if="error" class="reg-v2-error">{{ error }}</p>
    <div class="reg-v2-actions" style="margin-top: 8px">
      <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/auth/register">Регистрация</NuxtLink>
      <button class="reg-v2-btn reg-v2-btn--primary" type="submit" :disabled="pending">
        {{ pending ? 'Входим…' : 'ВОЙТИ  →' }}
      </button>
    </div>
  </form>
</template>