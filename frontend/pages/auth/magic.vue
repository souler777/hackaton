<script setup lang="ts">
/** Magic link landing: /auth/magic?token=… (MAGIC_LINK_URL on the backend), or paste the code from the letter. */
definePageMeta({ layout: 'auth' })
useHead({ title: 'Вход по ссылке — Ключ' })

const route = useRoute()
const auth = useAuthStore()
const toast = useToast()

const code = ref(typeof route.query.token === 'string' ? route.query.token : '')
const error = ref('')
const busy = ref(false)

async function verify() {
  error.value = ''
  if (!code.value.trim()) {
    error.value = 'Вставьте код из письма'
    return
  }
  busy.value = true
  try {
    await auth.verifyMagicLink(code.value.trim())
    toast.ok('Вход выполнен')
    navigateTo(auth.homePath, { replace: true })
  } catch (e) {
    error.value = errorText(e)
  } finally {
    busy.value = false
  }
}

onMounted(() => {
  if (code.value) verify()
})
</script>

<template>
  <div style="max-width: 640px">
    <p class="eyebrow">Вход по ссылке</p>
    <h1 class="display display--md title-in"><span><span>Подтверждаем</span></span><span><span class="accent">вход.</span></span></h1>
    <p class="lead">Если ссылка не открылась сама — вставьте код из письма.</p>
    <form style="margin-top: 32px" @submit.prevent="verify">
      <div class="field">
        <label for="code">Код из письма</label>
        <input id="code" v-model="code" type="text" autocomplete="one-time-code" spellcheck="false" />
      </div>
      <p v-if="error" class="form-error">{{ error }}</p>
      <div class="row">
        <NuxtLink to="/auth/login" class="btn btn--grey">← Назад</NuxtLink>
        <button class="btn" :class="{ 'is-loading': busy }" type="submit">Войти <UiIcon name="arrow" :size="16" class="arrow" /></button>
      </div>
    </form>
  </div>
</template>
