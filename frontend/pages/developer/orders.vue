<script setup lang="ts">
import type { OrderAccess, OrderCard } from '~/types/models'

definePageMeta({ layout: 'developer' })

import { mockOrders } from '~/mocks/orders'

const developer = useDeveloperStore()
const keys = useKeysStore()
const selectedId = ref<string | null>(null)

const cards = computed(() =>
  mockOrders.map((order) => ({
    ...order,
    access: keys.accessFor(order.taskId, developer.meId) as OrderAccess,
    keyHolderId: keys.byPain(order.taskId)?.holderDeveloperId,
  })),
)

const selected = computed(() => cards.value.find((order) => order.id === selectedId.value) ?? null)

const accessLabel: Record<OrderAccess, string> = {
  open: 'можно взять',
  'exclusive-you': 'ваш ключ',
  'locked-by-other': 'закрыто ключом',
}

function open(order: OrderCard) {
  selectedId.value = selectedId.value === order.id ? null : order.id
}
</script>

<template>
  <div>
    <h1 class="dev-h1">Заказы, где вы сильны.</h1>
    <div class="dev-orders">
      <button
        v-for="order in cards"
        :key="order.id"
        class="dev-card dev-order"
        :class="{ 'is-locked': order.access === 'locked-by-other' }"
        type="button"
        @click="open(order)"
      >
        <p class="dev-score">{{ order.matchPercent }}</p>
        <h2>{{ order.title }}</h2>
        <p class="dev-muted">{{ order.deadline }} · {{ order.budget }}</p>
        <span
          class="dev-pill"
          :class="{
            'dev-pill--good': order.access === 'exclusive-you',
            'dev-pill--lock': order.access === 'locked-by-other',
          }"
        >{{ accessLabel[order.access] }}</span>
      </button>
    </div>

    <article v-if="selected" class="dev-card" style="margin-top: 16px">
      <p class="dev-kicker">Карточка заказа · {{ selected.industry }}</p>
      <div class="dev-split">
        <div>
          <h2>{{ selected.title }}</h2>
          <p>{{ selected.pain }}</p>
          <p class="dev-muted">{{ selected.deadline }} · {{ selected.budget }}</p>
        </div>
        <p class="dev-score">{{ selected.matchPercent }}%<span>совпадение</span></p>
      </div>
      <p v-if="selected.access === 'open'" class="dev-note">Заказ открыт. Пилот запускает заказчик.</p>
      <p v-else-if="selected.access === 'exclusive-you'" class="dev-note">Похожие заказы по этой боли видите только вы.</p>
      <p v-else class="dev-note">Ключ на эту боль у другого разработчика. Взять заказ нельзя.</p>
    </article>
  </div>
</template>
