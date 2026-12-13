<script setup lang="ts">
definePageMeta({ layout: 'auth' })
useHead({ title: 'Вход — Ключ' })

const auth = useAuthStore()
const route = useRoute()
const toast = useToast()

const mode = ref<'password' | 'magic'>('password')
const email = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)
const sent = ref<null | { minutes: number; devLink?: string | null }>(null)

const demo = [
  { email: 'demo@example.com', who: 'Предприниматель' },
  { email: 'maxim@example.com', who: 'Разработчик' },
]

function afterLogin() {
  const next = typeof route.query.next === 'string' && route.query.next.startsWith('/') ? route.query.next : ''
  toast.ok(`Добро пожаловать, ${auth.firstName || 'коллега'}!`)
  navigateTo(next && auth.onboardingDone ? next : auth.homePath)
}

async function submit() {
  error.value = ''
  if (!email.value.trim()) {
    error.value = 'Укажите email'
    return
  }
  busy.value = true
  try {
    if (mode.value === 'password') {
      await auth.login(email.value.trim(), password.value)
      afterLogin()
    } else {
      const res = await auth.requestMagicLink(email.value.trim())
      sent.value = { minutes: res.expiresInMinutes, devLink: res.devLink }
    }
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}

function useDemo(addr: string) {
  mode.value = 'password'
  email.value = addr
  password.value = 'demo1234'
}
</script>

<template>
  <div class="auth">
    <div>
      <p class="eyebrow">Вход</p>
      <h1 class="display title-in"><span><span>С возвращением</span></span><span><span class="accent">в «Ключ».</span></span></h1>
      <p class="lead">Задачи, переписка и ключи ждут вас в кабинете.</p>

      <div class="auth__demo">
        <p class="label" style="margin-bottom: 10px">Демо-аккаунты · пароль demo1234</p>
        <div class="row">
          <button v-for="d in demo" :key="d.email" type="button" class="chip" @click="useDemo(d.email)">
            {{ d.who }}
          </button>
        </div>
      </div>
    </div>

    <form class="auth__form" @submit.prevent="submit">
      <div class="tabs" style="margin-bottom: 22px">
        <button type="button" :class="{ 'is-active': mode === 'password' }" @click="mode = 'password'; sent = null">
          Пароль
        </button>
        <button type="button" :class="{ 'is-active': mode === 'magic' }" @click="mode = 'magic'">Ссылка на почту</button>
      </div>

      <Transition name="fade" mode="out-in">
        <div v-if="sent" key="sent" class="auth__sent">
          <span class="auth__sent-icon"><UiIcon name="mail" :size="26" /></span>
          <h2 class="h2">Проверьте почту</h2>
          <p class="muted">
            Мы отправили ссылку для входа на <b>{{ email }}</b>. Она действует {{ sent.minutes }} мин. В письме есть и код —
            его можно ввести на странице подтверждения.
          </p>
          <div class="row" style="margin-top: 18px">
            <NuxtLink to="/auth/magic" class="btn btn--dark">Ввести код <UiIcon name="arrow" :size="16" class="arrow" /></NuxtLink>
            <a v-if="sent.devLink" :href="sent.devLink" class="btn btn--grey">Dev-ссылка</a>
          </div>
        </div>

        <div v-else key="form">
          <div class="field">
            <label for="email">Email</label>
            <input id="email" v-model="email" type="email" autocomplete="email" placeholder="you@company.ru" required />
          </div>
          <Transition name="fade">
            <div v-if="mode === 'password'" class="field">
              <label for="password">Пароль</label>
              <input id="password" v-model="password" type="password" autocomplete="current-password" required />
            </div>
          </Transition>
          <p v-if="mode === 'magic'" class="form-note">Пришлём одноразовую ссылку — пароль не нужен. Новый email станет аккаунтом.</p>
          <p v-if="error" class="form-error">{{ error }}</p>
          <div class="row row--between" style="margin-top: 8px">
            <NuxtLink to="/auth/register" class="link small">Нет аккаунта? Регистрация</NuxtLink>
            <button class="btn" :class="{ 'is-loading': busy }" type="submit">
              {{ mode === 'password' ? 'Войти' : 'Получить ссылку' }} <UiIcon name="arrow" :size="16" class="arrow" />
            </button>
          </div>
        </div>
      </Transition>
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

.auth__demo {
  margin-top: 40px;
  padding: 18px;
  border-radius: 18px;
  background: var(--surface-2);
}

.auth__sent-icon {
  display: grid;
  place-items: center;
  width: 56px;
  height: 56px;
  margin-bottom: 18px;
  border-radius: 18px;
  background: var(--accent-soft);
  color: var(--accent);
  animation: float 3s ease-in-out infinite;
}

@media (max-width: 860px) {
  .auth {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
