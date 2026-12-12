<script setup lang="ts">
definePageMeta({ layout: 'developer' })

import { mockOrders } from '~/mocks/orders'

const developer = useDeveloperStore()
const keys = useKeysStore()

const hero = computed(() => {
  return [...mockOrders].sort((a, b) => b.matchPercent - a.matchPercent)[0]
})

const access = computed(() => hero.value ? keys.accessFor(hero.value.taskId, developer.meId) : 'open')
</script>

<template>
  <div>
    <div class="dev-row">
      <h1 class="dev-h1">{{ developer.me?.name.split(' ')[0] }}, есть совпадение.</h1>
      <div class="dev-ring" :style="{ '--p': hero?.matchPercent ?? 0 }">{{ hero?.matchPercent }}</div>
    </div>
    <div v-if="hero" class="dev-grid">
      <article class="dev-card dev-card--light">
        <p class="dev-kicker">Рекомендовано</p>
        <p class="dev-big">01—</p>
        <h2>{{ hero.title }}</h2>
        <p class="dev-muted">{{ hero.pain }}</p>
        <div class="dev-actions">
          <NuxtLink class="dev-btn dev-btn--solid" to="/developer/orders">Смотреть заказы</NuxtLink>
        </div>
      </article>
      <article class="dev-card">
        <p class="dev-kicker">Доступ</p>
        <h2 v-if="access === 'exclusive-you'">Этот заказ под вашим ключом</h2>
        <h2 v-else-if="access === 'locked-by-other'">Ключ у другого разработчика</h2>
        <h2 v-else>Можно взять в работу</h2>
        <p class="dev-muted">{{ hero.industry }} · {{ hero.deadline }} · {{ hero.budget }}</p>
        <div style="margin-top: 28px">
          <p class="dev-muted">AI-интеграция</p>
          <div class="dev-meter">
            <i v-for="n in 10" :key="n" :class="{ on: n <= 8 }" />
          </div>
        </div>
      </article>
    </div>
  </div>
</template>
