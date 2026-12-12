<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const selected = ref<'solo' | 'company' | null>(auth.workFormat)

function continueNext() {
  if (!selected.value) return
  auth.setWorkFormat(selected.value)
  if (selected.value === 'company') {
    navigateTo('/onboarding/gosuslugi')
    return
  }
  navigateTo('/onboarding/done')
}
</script>

<template>
  <div>
    <p class="eyebrow">Формат работы</p>
    <h1 class="display">Как вы работаете?</h1>

    <div class="grid-2" style="margin-top: 40px">
      <button
        type="button"
        class="card-select"
        :class="selected === 'solo' ? 'card-select--light card-select--active' : ''"
        @click="selected = 'solo'"
      >
        <div>
          <div class="card-select__meta"><span>01</span></div>
          <h3 style="margin-top: 64px">Самостоятельно</h3>
          <p>Работаю как физлицо или ИП</p>
        </div>
      </button>
      <button
        type="button"
        class="card-select"
        :class="selected === 'company' ? 'card-select--light card-select--active' : ''"
        @click="selected = 'company'"
      >
        <div>
          <div class="card-select__meta"><span>02</span></div>
          <h3 style="margin-top: 64px">Есть компания</h3>
          <p>Юридическое лицо и команда</p>
        </div>
      </button>
    </div>

    <div class="row row--end" style="margin-top: 40px">
      <NuxtLink class="btn btn--ghost" to="/onboarding/role">← Назад</NuxtLink>
      <button class="btn" type="button" :disabled="!selected" @click="continueNext">
        Продолжить →
      </button>
    </div>
  </div>
</template>
