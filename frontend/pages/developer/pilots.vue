<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'В работе — Ключ' })

const pilots = usePilotsStore()
const dev = useDeveloperStore()
const chats = useChatsStore()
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
/** the developer cannot read tasks directly — take the title from the chat or the orders feed */
function titleOf(taskId: string) {
  return chats.items.find((c) => c.taskId === taskId)?.taskTitle || dev.orders.find((o) => o.taskId === taskId)?.title || 'Задача заказчика'
}
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="160" />
    <template v-else-if="pilots.items.length">
      <div v-if="pilots.items.length > 1" class="chips">
        <button v-for="p in pilots.items" :key="p.id" type="button" class="chip" :class="{ 'is-active': p.id === selected }" @click="selected = p.id">
          <span class="dot" :style="{ color: p.status === 'confirmed' ? '#23a35f' : p.status === 'failed' ? '#d23434' : '#6d97ff' }" />
          {{ titleOf(p.taskId).slice(0, 28) }} · {{ PILOT_STATUS[p.status] }}
        </button>
      </div>
      <Transition name="swap" mode="out-in">
        <DomainPilotCard v-if="current" :key="current.id" :pilot="current" role="developer" :title="titleOf(current.taskId)" />
      </Transition>
    </template>
    <template v-else>
      <UiHero eyebrow="В работе" :title="'Пока ничего\nне в работе.'" sub="Работа начинается, когда заказчик выбирает вас в переписке." icon="bolt" size="md" />
      <UiEmpty title="Как получить работу" text="Откликайтесь на заказы и держите профиль сильным: проекты и проверенный код поднимают вас в подборке." icon="bolt">
        <NuxtLink to="/developer/orders" class="btn">Смотреть заказы</NuxtLink>
      </UiEmpty>
    </template>
  </div>
</template>
