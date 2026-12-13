<script setup lang="ts">
definePageMeta({ layout: 'auth' })
useHead({ title: 'Регистрация — Ключ' })

const auth = useAuthStore()
const toast = useToast()

const displayName = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  if (password.value.length < 6) {
    error.value = 'Пароль — минимум 6 символов'
    return
  }
  busy.value = true
  try {
    await auth.register(email.value.trim(), password.value, displayName.value.trim())
    toast.ok('Аккаунт создан. Осталось пара шагов.')
    navigateTo('/onboarding/role')
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="auth">
    <div>
      <p class="eyebrow">Начало работы</p>
      <h1 class="display title-in"><span><span>Создайте</span></span><span><span>аккаунт</span></span></h1>
      <p class="lead">Дальше выберете роль: бизнес с задачей или разработчик с решением.</p>
      <ul class="ticks" style="margin-top: 28px">
        <li>AI поможет сформулировать задачу и результат в цифрах</li>
        <li>Подбор по подтверждённым результатам, а не по отзывам</li>
        <li>Оплата за результат, который можно проверить</li>
      </ul>
    </div>

    <form class="auth__form" @submit.prevent="submit">
      <div class="field">
        <label for="name">Имя или компания</label>
        <input id="name" v-model="displayName" type="text" autocomplete="name" placeholder="Алексей Смирнов" />
      </div>
      <div class="field">
        <label for="email">Email</label>
        <input id="email" v-model="email" type="email" autocomplete="email" placeholder="you@company.ru" required />
      </div>
      <div class="field">
        <label for="password">Пароль</label>
        <input id="password" v-model="password" type="password" autocomplete="new-password" placeholder="Минимум 6 символов" required />
      </div>
      <p v-if="error" class="form-error">{{ error }}</p>
      <div class="row row--between" style="margin-top: 8px">
        <NuxtLink to="/auth/login" class="link small">Уже есть аккаунт</NuxtLink>
        <button class="btn" :class="{ 'is-loading': busy }" type="submit">
          Продолжить <UiIcon name="arrow" :size="16" class="arrow" />
        </button>
      </div>
    </form>
  </div>
</template>

<style scoped>
.auth {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
  gap: clamp(24px, 5vw, 64px);
  align-items: start;
}

.auth__form {
  padding: 28px;
  border: 1px solid var(--frame);
  border-radius: var(--r);
  background: #fff;
  animation: rise 0.7s 0.15s var(--ease) both;
}

@media (max-width: 860px) {
  .auth {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
