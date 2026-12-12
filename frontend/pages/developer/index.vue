<script setup lang="ts">
definePageMeta({ layout: 'developer' })

import { mockOrders } from '~/mocks/orders'

const developer = useDeveloperStore()
const keys = useKeysStore()

const hero = computed(() => [...mockOrders].sort((a, b) => b.matchPercent - a.matchPercent)[0])

const accessLabel = computed(() => {
  if (!hero.value) return 'КЛЮЧ СВОБОДЕН'
  const a = keys.accessFor(hero.value.taskId, developer.meId)
  if (a === 'exclusive-you') return 'ВАШ КЛЮЧ'
  if (a === 'locked-by-other') return 'КЛЮЧ ЗАНЯТ'
  return 'КЛЮЧ СВОБОДЕН'
})

const firstName = computed(() => (developer.me?.name || 'Максим').split(' ')[0])

const dateLabel = computed(() =>
  new Date()
    .toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' })
    .toUpperCase(),
)

const activeKey = computed(() => keys.activeFor(developer.meId)[0] || keys.keys[0])
</script>

<template>
  <div>
    <section class="hero-row">
      <div>
        <div class="eyebrow">КАБИНЕТ РАЗРАБОТЧИКА · {{ dateLabel }}</div>
        <h1>{{ firstName }},<br />есть совпадение.</h1>
      </div>
      <div class="match-score">
        <span>AI / MATCH</span>
        <b>{{ hero?.matchPercent ?? 94 }}</b>
        <small>% СООТВЕТСТВИЯ</small>
      </div>
    </section>

    <section class="developer-grid">
      <article v-if="hero" class="recommended white-panel">
        <div class="panel-head">
          <span>РЕКОМЕНДОВАННАЯ ПРОБЛЕМА</span>
          <span class="status success">НОВАЯ</span>
        </div>
        <div class="big-index">01—</div>
        <h2>{{ hero.title }}</h2>
        <p>{{ hero.pain }}</p>
        <div class="task-meta">
          <span>{{ hero.budget }}</span>
          <span>{{ hero.deadline }}</span>
          <span>{{ accessLabel }}</span>
        </div>
        <NuxtLink class="black-btn" to="/developer/orders">
          ИЗУЧИТЬ ПРОБЛЕМУ
          <UiPixelIcon name="arrow" :size="18" />
        </NuxtLink>
      </article>

      <article class="key-feature" @click="navigateTo('/developer/keys')">
        <div class="key-top">
          <span class="status">АКТИВНЫЙ КЛЮЧ</span>
          <span>№ {{ activeKey?.id || 'K-0482' }}</span>
        </div>
        <div class="giant-key"><UiPixelIcon name="key" :size="110" /></div>
        <p>
          {{ activeKey?.painLabel || 'АВТОМАТИЗАЦИЯ' }}<br />
          {{ activeKey?.industry || 'ОБРАБОТКИ ЗАЯВОК' }}
        </p>
        <div class="timer">
          <small>ОСТАЛОСЬ</small>
          <b>{{ activeKey?.daysLeft ?? 14 }}</b>
          <span>ДНЕЙ</span>
        </div>
      </article>

      <article class="stats-panel dark-panel">
        <div class="panel-head">
          <span>СТАТИСТИКА / 30 ДНЕЙ</span>
          <UiPixelIcon name="chart" />
        </div>
        <div class="stats-row"><b>8</b><span>НОВЫХ<br />СОВПАДЕНИЙ</span></div>
        <div class="stats-row"><b>3</b><span>ЗАЯВКИ<br />НА ПИЛОТ</span></div>
        <div class="sparkline"><i /><i /><i /><i /><i /><i /><i /><i /></div>
      </article>

      <article class="expertise-mini">
        <span>МОЯ ЭКСПЕРТИЗА</span>
        <h3>AI-интеграции</h3>
        <strong>ПРОДВИНУТЫЙ / 86</strong>
        <div class="block-meter">
          <i v-for="n in 10" :key="n" :class="{ on: n <= 9 }" />
        </div>
        <NuxtLink to="/developer/categories">ВСЕ КАТЕГОРИИ →</NuxtLink>
      </article>
    </section>
  </div>
</template>
