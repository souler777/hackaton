<script setup lang="ts">
import type { UserRole } from '~/types/models'

definePageMeta({ layout: 'auth' })
useHead({ title: 'Выбор роли — Ключ' })

const auth = useAuthStore()
const toast = useToast()
const busy = ref(false)
/** the server locks the role once it is saved */
const locked = computed(() => Boolean(auth.role))
const selected = ref<UserRole | null>(auth.role || auth.pendingRole)

const options = [
  { role: 'entrepreneur' as const, n: '01', icon: 'files', title: 'Заказчик', text: 'Компания с задачей, которую нужно решить.' },
  { role: 'developer' as const, n: '02', icon: 'code', title: 'Исполнитель', text: 'Компания-разработчик, которая решает задачи бизнеса.' },
]

function pick(role: UserRole) {
  if (locked.value) return
  selected.value = role
  auth.pendingRole = role
}

/** only legal entities work on the platform: the role is saved with the «company» format, next is verification */
async function next() {
  if (!selected.value) return
  busy.value = true
  try {
    if (!auth.role || auth.workFormat !== 'company') await auth.saveOnboarding({ role: selected.value, workFormat: 'company' })
    navigateTo(auth.companyVerified ? auth.nextOnboardingStep : '/onboarding/gosuslugi')
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div>
    <p class="eyebrow">Начало работы</p>
    <h1 class="display title-in"><span><span>Выберите</span></span><span><span>свою роль</span></span></h1>

    <div class="grid-2 stagger" style="margin-top: 36px">
      <button
        v-for="o in options"
        :key="o.role"
        type="button"
        class="choice"
        :class="{ 'is-active': selected === o.role }"
        :disabled="locked && selected !== o.role"
        :aria-pressed="selected === o.role"
        @click="pick(o.role)"
      >
        <span class="choice__top">
          {{ o.n }}
          <UiIcon :name="o.icon" :size="30" />
        </span>
        <h3>{{ o.title }}</h3>
        <p>{{ o.text }}</p>
        <span class="choice__cta">{{ selected === o.role ? 'Выбрано →' : 'Выбрать →' }}</span>
      </button>
    </div>

    <p v-if="locked" class="form-note" style="margin-top: 16px">
      Роль уже закреплена за аккаунтом. Для другой роли нужен отдельный аккаунт.
    </p>
    <p v-else class="small muted" style="margin: 16px 0 0">На платформе работают только юридические лица — на следующем шаге подтвердим компанию.</p>

    <div class="row row--end" style="margin-top: 24px">
      <button class="btn" :class="{ 'is-loading': busy }" type="button" :disabled="!selected" @click="next">
        Продолжить <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>
