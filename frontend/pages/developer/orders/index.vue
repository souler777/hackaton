<script setup lang="ts">
import type { OrderAccess } from '~/types/models'

definePageMeta({ layout: 'developer' })
useHead({ title: 'Заказы — Ключ' })

const dev = useDeveloperStore()
const loading = ref(!dev.ordersLoaded)
const filter = ref<'all' | OrderAccess>('all')
const updatedAt = ref<string | null>(null)

onMounted(async () => {
  try {
    await dev.fetchOrders()
    updatedAt.value = new Date().toISOString()
  } catch (e) {
    useToast().error(e)
  } finally {
    loading.value = false
  }
})

const list = computed(() => {
  const base = [...dev.orders].sort((a, b) => b.matchPercent - a.matchPercent)
  return filter.value === 'all' ? base : base.filter((o) => o.access === filter.value)
})
</script>

<template>
  <div class="page">
    <UiHero
      :eyebrow="`Бизнес-проблемы / ${dev.orders.length}`"
      :title="'Заказы,\nгде вы сильны.'"
      sub="Подборка по вашим доказательствам и подтверждённым пилотам. Заказы под чужим ключом закрыты."
      icon="search"
    >
      <div class="chips" style="margin-top: 22px">
        <button
          v-for="(label, k) in { all: 'Все', open: 'Можно взять', 'exclusive-you': 'Ваш ключ', 'locked-by-other': 'Закрыто' }"
          :key="k"
          type="button"
          class="chip"
          :class="{ 'is-active': filter === k }"
          @click="filter = k as typeof filter"
        >
          {{ label }}
        </button>
      </div>
    </UiHero>

    <UiSkeleton v-if="loading" :rows="2" :height="200" />
    <TransitionGroup v-else-if="list.length" name="list" tag="div" class="grid-3">
      <NuxtLink
        v-for="(o, i) in list"
        :key="o.id"
        :to="`/developer/orders/${o.id}`"
        class="card card--hover order"
        :class="{ 'card--dark': i === 0 && filter === 'all', 'is-locked': o.access === 'locked-by-other' }"
      >
        <span class="big-num order__pct" :class="{ 'order__pct--light': i === 0 && filter === 'all' }"><UiCountUp :value="Math.round(o.matchPercent)" /></span>
        <p class="caps" style="margin: 6px 0 2px">% match</p>
        <p class="caps muted" style="margin: 0 0 18px">{{ String(i + 1).padStart(2, '0') }} / {{ o.industry }}</p>
        <h3 class="order__title">{{ o.title }}</h3>
        <div class="order__foot">
          <span class="pill" :class="{ 'pill--accent': o.access === 'exclusive-you', 'pill--warn': o.access === 'locked-by-other' }">
            <UiIcon :name="o.access === 'locked-by-other' ? 'lock' : 'key'" :size="13" /> {{ ORDER_ACCESS[o.access] }}
          </span>
          <span class="order__budget num">{{ o.budget }}</span>
        </div>
      </NuxtLink>
    </TransitionGroup>
    <UiEmpty v-else title="Заказов нет" text="Как только появятся задачи под ваши компетенции — они будут здесь." icon="search">
      <NuxtLink to="/developer/profile" class="btn">Усилить профиль</NuxtLink>
    </UiEmpty>
  </div>
</template>

<style scoped>
.order {
  display: flex !important;
  flex-direction: column;
  min-height: 330px;
}

.order.is-locked {
  opacity: 0.7;
}

.order__pct {
  color: var(--accent);
  font-size: clamp(60px, 7vw, 88px);
}

.order__pct--light {
  color: #8fb0ff;
}

.order__title {
  margin: 0 0 18px;
  font-family: var(--font-display);
  font-size: clamp(20px, 2vw, 26px);
  font-weight: 600;
  line-height: 1.05;
  letter-spacing: -0.05em;
}

.order__foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: auto;
}

.order__budget {
  font-size: 18px;
  font-weight: 600;
}
</style>
