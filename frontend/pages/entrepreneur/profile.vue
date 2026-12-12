<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Профиль — Ключ' })

const auth = useAuthStore()
const tasks = useTasksStore()
const pilots = usePilotsStore()

onMounted(() => {
  tasks.fetchAll().catch(() => undefined)
  pilots.fetchAll().catch(() => undefined)
})

const confirmed = computed(() => pilots.items.filter((p) => p.status === 'confirmed').length)

function logout() {
  auth.logout()
  navigateTo('/')
}
</script>

<template>
  <div class="page">
    <div class="pf">
      <div class="card card--dark pf__ava">
        <span>{{ auth.initials }}</span>
      </div>
      <UiHero :eyebrow="auth.companyVerified ? 'Компания подтверждена' : 'Профиль предпринимателя'" :title="auth.displayName" size="md" :sub="auth.email" :icon="auth.companyVerified ? 'shield' : 'user'" />
      <UiStatTile :value="tasks.items.length" label="Задач" tone="blue" />
    </div>

    <div class="grid-3">
      <section class="card">
        <p class="eyebrow">01 / Формат</p>
        <h3 class="h3">{{ auth.workFormat === 'company' ? 'Компания' : 'Самостоятельно' }}</h3>
        <p class="small muted" style="margin: 0">
          {{ auth.workFormat === 'company' ? (auth.companyVerified ? 'Реквизиты получены через Госуслуги' : 'Ждёт верификации') : 'Самозанятый или ИП' }}
        </p>
      </section>
      <section class="card">
        <p class="eyebrow">02 / Пилоты</p>
        <h3 class="h3">{{ pilots.running.length }} в работе · {{ confirmed }} подтверждено</h3>
        <NuxtLink to="/entrepreneur/pilots" class="link small">Открыть пилоты →</NuxtLink>
      </section>
      <section class="card card--grey">
        <p class="eyebrow">03 / Аккаунт</p>
        <h3 class="h3">Роль: предприниматель</h3>
        <button type="button" class="btn btn--dark btn--sm" style="margin-top: 8px" @click="logout">Выйти <UiIcon name="logout" :size="14" /></button>
      </section>
    </div>
  </div>
</template>

<style scoped>
.pf {
  display: grid;
  grid-template-columns: 190px minmax(0, 1fr) 200px;
  gap: 14px;
}

.pf__ava {
  display: flex;
  align-items: flex-start;
  border-radius: var(--r-lg);
}

.pf__ava span {
  font-family: var(--font-display);
  font-size: 72px;
  font-weight: 600;
  letter-spacing: -0.06em;
  line-height: 1;
}

@media (max-width: 900px) {
  .pf {
    grid-template-columns: 1fr;
  }
  .pf__ava {
    display: none;
  }
}
</style>
