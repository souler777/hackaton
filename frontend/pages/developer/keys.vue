<script setup lang="ts">
definePageMeta({ layout: 'developer' })
const developer = useDeveloperStore()
const keys = useKeysStore()
const active = computed(() => keys.activeFor(developer.meId))
const history = computed(() => keys.historyFor(developer.meId))
const states = ['СВОБОДЕН', 'ПОЛУЧЕН', 'АКТИВЕН', 'ОТОБРАН', 'ПЕРЕДАН']

function stamp(iso: string) {
  const date = new Date(iso)
  const dd = String(date.getDate()).padStart(2, '0')
  const mm = String(date.getMonth() + 1).padStart(2, '0')
  const yy = String(date.getFullYear()).slice(-2)
  return `${dd}.${mm}.${yy}`
}
</script>

<template>
  <section class="keys-page">
    <div class="section-head">
      <div>
        <div class="eyebrow">ONE KEY PER PAIN™</div>
        <h1>Ваши ключи.</h1>
      </div>
      <p>Один подтверждённый результат.<br />Одна категория. Один владелец.</p>
    </div>

    <article v-for="key in active" :key="key.id" class="active-key">
      <div class="key-visual">
        <UiPixelIcon name="key" :size="150" />
        <span>{{ key.id.toUpperCase() }}</span>
      </div>
      <div class="key-info">
        <span class="status success">АКТИВЕН</span>
        <h2>{{ key.painLabel }}</h2>
        <p>{{ key.industry.toUpperCase() }} / ПОДТВЕРЖДЁННЫЙ ПИЛОТ</p>
        <div class="confirmed">
          <span>ПОДТВЕРЖДЁННЫЙ ЭФФЕКТ</span>
          <b>{{ key.confirmedEffect }}</b>
          <small>РЕЗУЛЬТАТ ПИЛОТА</small>
        </div>
        <button class="revoke-key" type="button" @click="keys.revoke(key.id)">ОТОЗВАТЬ КЛЮЧ</button>
      </div>
      <div class="key-timer">
        <span>ОСТАЛОСЬ</span>
        <b>{{ key.daysLeft }}</b>
        <small>ДНЕЙ</small>
        <strong>до {{ stamp(key.expiresAt) }}</strong>
        <i>ДОСТУП К КАТЕГОРИИ АКТИВЕН</i>
      </div>
    </article>

    <div v-if="!active.length" class="keys-empty">
      <UiPixelIcon name="key" :size="64" />
      <h2>Активных ключей нет.</h2>
      <p>Завершите пилот и подтвердите KPI, чтобы получить ключ категории.</p>
    </div>

    <div class="key-state-strip">
      <div v-for="(state, index) in states" :key="state" :class="{ current: index === 2 && active.length }">
        <span>{{ String(index + 1).padStart(2, '0') }}</span>
        <UiPixelIcon name="key" :size="28" />
        <b>{{ state }}</b>
      </div>
    </div>

    <div v-if="history.length" class="history-table">
      <div>
        <span>ИСТОРИЯ ВЛАДЕНИЯ</span>
        <span>ПЕРИОД</span>
        <span>РЕЗУЛЬТАТ</span>
        <span>СТАТУС</span>
      </div>
      <div v-for="key in history" :key="key.id">
        <b>{{ key.painLabel }}</b>
        <span>{{ stamp(key.grantedAt) }} — {{ stamp(key.expiresAt) }}</span>
        <span>{{ key.confirmedEffect }}</span>
        <span class="status warn">{{ key.revoked ? 'ОТОЗВАН' : 'ИСТЁК' }}</span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.active-key + .active-key {
  margin-top: 12px;
}

.key-info h2 {
  overflow-wrap: anywhere;
}

.confirmed b {
  line-height: 1.05;
}

.revoke-key {
  margin-top: 24px;
  padding: 10px 0 0;
  border: 0;
  border-top: 1px solid #bbb;
  background: transparent;
  color: #686865;
  font: 700 8px/1 'IBM Plex Mono', monospace;
  letter-spacing: .08em;
}

.keys-empty {
  padding: 45px 28px;
  border: 2px solid var(--ink);
  border-radius: 17px;
  background: #fff;
}

.keys-empty h2 {
  margin: 28px 0 10px;
}

@media (max-width: 600px) {
  .history-table {
    overflow-x: auto;
  }

  .history-table > div {
    min-width: 720px;
  }
}
</style>
