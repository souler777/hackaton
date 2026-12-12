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
  open: 'ПИЛОТ ОТКРЫТ',
  'exclusive-you': 'ВАШ КЛЮЧ',
  'locked-by-other': 'ЗАКРЫТО КЛЮЧОМ',
}

function open(order: OrderCard) {
  selectedId.value = selectedId.value === order.id ? null : order.id
}
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <div class="eyebrow">БИЗНЕС-ПРОБЛЕМЫ / {{ String(cards.length).padStart(2, '0') }}</div>
        <h1>Заказы,<br />где вы сильны.</h1>
      </div>
      <p>Подборка по подтверждённой<br />экспертизе и доступным ключам.</p>
    </div>

    <div class="orders-grid">
      <button
        v-for="(order, index) in cards"
        :key="order.id"
        class="order-card"
        :class="{ selected: selectedId === order.id, 'is-locked': order.access === 'locked-by-other' }"
        type="button"
        :aria-expanded="selectedId === order.id"
        @click="open(order)"
      >
        <div><b>{{ order.matchPercent }}</b><span>% MATCH</span></div>
        <small>{{ String(index + 1).padStart(2, '0') }} / {{ order.industry.toUpperCase() }}</small>
        <h2>{{ order.title }}</h2>
        <footer>
          <span class="status" :class="{ success: order.access !== 'locked-by-other', warn: order.access === 'locked-by-other' }">
            {{ accessLabel[order.access] }}
          </span>
          <strong>{{ order.budget }}</strong>
        </footer>
      </button>
    </div>

    <section v-if="selected" class="pain-page selected-order">
      <div class="pain-hero">
        <div>
          <span class="status" :class="{ success: selected.access !== 'locked-by-other', warn: selected.access === 'locked-by-other' }">
            {{ accessLabel[selected.access] }}
          </span>
          <div class="eyebrow">{{ selected.industry.toUpperCase() }} / {{ selected.id.toUpperCase() }}</div>
          <h1>{{ selected.title }}</h1>
        </div>
        <div class="free-key">
          <UiPixelIcon name="key" :size="90" />
          <span>ДОСТУП К ЗАКАЗУ</span>
          <b>{{ selected.access === 'locked-by-other' ? 'LOCK' : selected.access === 'exclusive-you' ? 'YOURS' : 'FREE' }}</b>
        </div>
      </div>

      <div class="pain-grid">
        <article class="pain-description">
          <span>ПРОБЛЕМА</span>
          <p>{{ selected.pain }}</p>
          <div class="kpi-row">
            <div><b>{{ selected.deadline }}</b><span>СРОК</span></div>
            <div><b>{{ selected.budget }}</b><span>БЮДЖЕТ</span></div>
          </div>
        </article>
        <article class="requirements dark-panel">
          <span>УСЛОВИЯ ДОСТУПА</span>
          <ul>
            <li v-if="selected.access === 'open'">Заказ открыт для подходящих разработчиков</li>
            <li v-else-if="selected.access === 'exclusive-you'">Эксклюзивный доступ по вашему ключу</li>
            <li v-else>Ключ на эту боль принадлежит другому разработчику</li>
            <li>Пилот запускает заказчик</li>
            <li>KPI фиксируются до начала работы</li>
          </ul>
        </article>
        <aside class="ai-summary">
          <UiPixelIcon name="spark" />
          <span>AI / ОЦЕНКА</span>
          <b>{{ selected.matchPercent }}%</b>
          <p>Соответствие вашему профилю подтверждённых компетенций.</p>
        </aside>
      </div>
    </section>
  </section>
</template>

<style scoped>
.order-card {
  font: inherit;
}

.order-card.selected {
  outline: 3px solid var(--ink);
  outline-offset: 3px;
}

.order-card.is-locked {
  opacity: .78;
}

.order-card footer strong {
  font-size: 14px;
}

.selected-order {
  margin-top: 48px;
}

.kpi-row {
  flex-wrap: wrap;
  gap: 18px;
}

.kpi-row b {
  font-size: 24px;
}

@media (max-width: 600px) {
  .pain-hero h1 {
    font-size: 43px;
  }
}
</style>
