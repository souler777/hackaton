<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const selected = ref<'solo' | 'company' | null>(auth.workFormat)

const pending = ref(false)
const error = ref('')

async function continueNext() {
  if (!selected.value) return
  auth.setWorkFormat(selected.value)
  if (auth.isDeveloper) {
    await navigateTo('/onboarding/projects')
    return
  }
  if (selected.value === 'company') {
    await navigateTo('/onboarding/gosuslugi')
    return
  }
  pending.value = true
  error.value = ''
  try {
    await auth.syncOnboarding()
    await navigateTo('/onboarding/done')
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : 'Не удалось сохранить профиль'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <p class="reg-v2-kicker">ФОРМАТ РАБОТЫ</p>
  <h1 class="reg-v2-title">Как вы<br />работаете?</h1>

  <div class="reg-v2-cards">
    <button
      type="button"
      class="reg-v2-card"
      :class="{ 'is-selected': selected === 'solo' }"
      @click="selected = 'solo'"
    >
      <span class="reg-v2-card-num">01</span>
      <img class="reg-v2-card-icon reg-v2-card-icon--sm" src="/figma-icons/user-round.svg" alt="" />
      <h2>Самостоятельно</h2>
      <p>Самозанятый или ИП</p>
    </button>

    <button
      type="button"
      class="reg-v2-card"
      :class="{ 'is-selected': selected === 'company' }"
      @click="selected = 'company'"
    >
      <span class="reg-v2-card-num">02</span>
      <img class="reg-v2-card-icon reg-v2-card-icon--sm" src="/figma-icons/users-round.svg" alt="" />
      <h2>Есть компания</h2>
      <p>Юрлицо и команда</p>
    </button>
  </div>

  <p v-if="error" class="reg-v2-error">{{ error }}</p>

  <div class="reg-v2-actions">
    <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/onboarding/role">← НАЗАД</NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="!selected || pending" @click="continueNext">
      {{ pending ? 'СОХРАНЯЕМ…' : 'ПРОДОЛЖИТЬ  →' }}
    </button>
  </div>
</template>