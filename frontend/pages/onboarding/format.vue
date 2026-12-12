<script setup lang="ts">
import type { WorkFormat } from '~/types/models'

definePageMeta({ layout: 'auth' })
useHead({ title: 'Формат работы — Ключ' })

const auth = useAuthStore()
const toast = useToast()
const role = computed(() => auth.role || auth.pendingRole)
const selected = ref<WorkFormat | null>(auth.workFormat)
const busy = ref(false)

onMounted(() => {
  if (!role.value) navigateTo('/onboarding/role', { replace: true })
})

const options = [
  { value: 'solo' as const, n: '01', icon: 'user', title: 'Самостоятельно', text: 'Самозанятый или ИП' },
  { value: 'company' as const, n: '02', icon: 'grid', title: 'Есть компания', text: 'Юрлицо и команда' },
]

async function next() {
  if (!selected.value || !role.value) return
  busy.value = true
  try {
    await auth.saveOnboarding({ role: role.value, workFormat: selected.value })
    if (selected.value === 'company' && !auth.companyVerified) return navigateTo('/onboarding/gosuslugi')
    navigateTo(auth.role === 'developer' ? '/onboarding/skills' : '/onboarding/done')
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div>
    <p class="eyebrow">Формат работы</p>
    <h1 class="display title-in"><span><span>Как вы</span></span><span><span>работаете?</span></span></h1>

    <div class="grid-2 stagger" style="margin-top: 36px">
      <button
        v-for="o in options"
        :key="o.value"
        type="button"
        class="choice"
        :class="{ 'is-active': selected === o.value }"
        :aria-pressed="selected === o.value"
        @click="selected = o.value"
      >
        <span class="choice__top">
          {{ o.n }}
          <UiIcon :name="o.icon" :size="28" />
        </span>
        <h3>{{ o.title }}</h3>
        <p>{{ o.text }}</p>
      </button>
    </div>

    <div class="row row--end" style="margin-top: 24px">
      <NuxtLink to="/onboarding/role" class="btn btn--grey">← Назад</NuxtLink>
      <button class="btn" :class="{ 'is-loading': busy }" type="button" :disabled="!selected" @click="next">
        Продолжить <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>
