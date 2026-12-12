<script setup lang="ts">
import type { Key } from '~/types/models'

defineProps<{
  active: Key[]
  history: Key[]
  editable?: boolean
}>()

const store = useKeysStore()

function stamp(iso: string) {
  const date = new Date(iso)
  const dd = String(date.getDate()).padStart(2, '0')
  const mm = String(date.getMonth() + 1).padStart(2, '0')
  const yy = String(date.getFullYear()).slice(-2)
  return `${dd}.${mm}.${yy}`
}
</script>

<template>
  <div class="dev-list">
    <p v-if="!active.length" class="dev-card dev-note" style="margin-top: 0">
      Ключей нет — закрой пилот по KPI.
    </p>
    <article v-for="key in active" :key="key.id" class="dev-card">
      <div class="dev-row">
        <div>
          <p class="dev-kicker">{{ key.industry }}</p>
          <h2>{{ key.painLabel }}</h2>
          <p class="dev-muted">{{ key.confirmedEffect }}</p>
        </div>
        <div>
          <p class="dev-score">{{ key.daysLeft }}<span>дней</span></p>
          <p class="dev-muted">до {{ stamp(key.expiresAt) }}</p>
        </div>
      </div>
      <div v-if="editable" class="dev-actions">
        <button class="dev-btn" type="button" @click="store.revoke(key.id)">Отозвать</button>
      </div>
    </article>
    <section v-if="history.length" class="dev-card">
      <p class="dev-kicker">История</p>
      <ul class="dev-list">
        <li v-for="key in history" :key="key.id" class="dev-row">
          <span>{{ key.painLabel }}</span>
          <span class="dev-pill">отозван</span>
        </li>
      </ul>
    </section>
  </div>
</template>
