<script setup lang="ts">
definePageMeta({ layout: 'developer' })
const developer = useDeveloperStore()
const keys = useKeysStore()
const pilots = computed(() => keys.forDeveloper(developer.meId))
const effects: Record<string, string> = {
  'pilot-2': '−17%',
  'pilot-1': '−24%',
}

const statusLabel = {
  active: 'в работе',
  awaiting_confirm: 'ждём заказчика',
  confirmed: 'результат подтверждён',
  failed: 'не подтверждён',
} as const
</script>

<template>
  <div>
    <h1 class="dev-h1">Пилоты</h1>
    <div class="dev-list">
      <article v-for="pilot in pilots" :key="pilot.id" class="dev-card">
        <div class="dev-row">
          <div>
            <p class="dev-kicker">{{ statusLabel[pilot.status] }}</p>
            <h2>{{ pilot.status === 'confirmed' ? 'Результат подтверждён.' : 'Пилот в работе.' }}</h2>
            <p>{{ pilot.kpi }}</p>
          </div>
          <p v-if="effects[pilot.id]" class="dev-delta">{{ effects[pilot.id] }}</p>
        </div>
        <div class="dev-actions">
          <button
            v-if="pilot.status === 'active'"
            class="dev-btn dev-btn--solid"
            type="button"
            @click="keys.submitPilot(pilot.id)"
          >
            Отправить на подтверждение
          </button>
          <span v-else-if="pilot.status === 'awaiting_confirm'" class="dev-pill">Ожидание confirm</span>
          <span v-else-if="pilot.status === 'confirmed'" class="dev-pill dev-pill--good">Ключ выдан</span>
        </div>
      </article>
      <p v-if="!pilots.length" class="dev-muted">Пилотов пока нет.</p>
    </div>
  </div>
</template>
