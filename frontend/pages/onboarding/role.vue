<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const route = useRoute()
const selected = ref<'entrepreneur' | 'developer' | null>(auth.role)

onMounted(() => {
  const q = route.query.role
  if (q === 'entrepreneur' || q === 'developer') {
    selected.value = q
  }
})

function pick(role: 'entrepreneur' | 'developer') {
  selected.value = role
}

function continueNext() {
  if (!selected.value) return
  auth.setRole(selected.value)
  navigateTo('/onboarding/format')
}
</script>

<template>
  <p class="reg-v2-kicker">НАЧАЛО РАБОТЫ</p>
  <h1 class="reg-v2-title">Выберите<br />свою роль</h1>

  <div class="reg-v2-cards">
    <button
      type="button"
      class="reg-v2-card"
      :class="{ 'is-selected': selected === 'entrepreneur' }"
      @click="pick('entrepreneur')"
    >
      <div class="reg-v2-card-head">
        <span class="reg-v2-card-num">01</span>
        <img class="reg-v2-card-icon" src="/figma-icons/building-2.svg" alt="" />
      </div>
      <h2>Предприниматель</h2>
      <p>Ищу решение для бизнеса.</p>
      <span class="reg-v2-card-cta">
        {{ selected === 'entrepreneur' ? 'ВЫБРАНО' : 'ВЫБРАТЬ' }} →
      </span>
    </button>

    <button
      type="button"
      class="reg-v2-card"
      :class="{ 'is-selected': selected === 'developer' }"
      @click="pick('developer')"
    >
      <div class="reg-v2-card-head">
        <span class="reg-v2-card-num">02</span>
        <img class="reg-v2-card-icon" src="/figma-icons/code-xml.svg" alt="" />
      </div>
      <h2>Разработчик</h2>
      <p>Решаю задачи бизнеса.</p>
      <span class="reg-v2-card-cta">
        {{ selected === 'developer' ? 'ВЫБРАНО' : 'ВЫБРАТЬ' }} →
      </span>
    </button>
  </div>

  <div class="reg-v2-actions">
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="!selected" @click="continueNext">
      ПРОДОЛЖИТЬ  →
    </button>
  </div>
</template>