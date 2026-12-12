<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'Пилоты — Ключ' })

const pilots = usePilotsStore()
const dev = useDeveloperStore()
const loading = ref(true)
const selected = ref('')

onMounted(async () => {
  try {
    await Promise.all([pilots.fetchAll(), dev.ordersLoaded ? null : dev.fetchOrders()])
    selected.value = (pilots.running[0] || pilots.items[0])?.id || ''
  } catch (e) {
    useToast().error(e)
  } finally {
    loading.value = false
  }
})

const current = computed(() => pilots.byId(selected.value))
/** the developer cannot read tasks directly — take the title from the orders feed when it is there */
function titleOf(taskId: string) {
  return dev.orders.find((o) => o.taskId === taskId)?.title || 'Пилот по задаче заказчика'
}
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="160" />
    <template v-else-if="pilots.items.length">
      <div v-if="pilots.items.length > 1" class="chips">
        <button v-for="p in pilots.items" :key="p.id" type="button" class="chip" :class="{ 'is-active': p.id === selected }" @click="selected = p.id">
          <span class="dot" :style="{ color: p.status === 'confirmed' ? '#23a35f' : p.status === 'failed' ? '#d23434' : '#6d97ff' }" />
          {{ PILOT_STATUS[p.status] }} · {{ p.kpi.slice(0, 24) }}
        </button>
      </div>
      <Transition name="swap" mode="out-in">
        <DomainPilotCard v-if="current" :key="current.id" :pilot="current" role="developer" :title="titleOf(current.taskId)" />
      </Transition>
    </template>
    <template v-else>
      <UiHero eyebrow="Пилоты" :title="'Пилотов\nпока нет.'" sub="Заказчик приглашает на рокировку из подборки, после неё стартует пилот." icon="bolt" />
      <UiEmpty title="Как попасть в пилот" text="Держите профиль сильным: доказательства и проверенный код поднимают вас в подборке." icon="bolt">
        <NuxtLink to="/developer/orders" class="btn">Смотреть заказы</NuxtLink>
      </UiEmpty>
    </template>
  </div>
</template>
