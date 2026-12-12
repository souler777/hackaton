<script setup lang="ts">
import type { PilotStatus } from '~/types/models'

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

const progressByStatus: Record<PilotStatus, number> = {
  active: 68,
  awaiting_confirm: 85,
  confirmed: 100,
  failed: 35,
}

const milestones = ['ДАННЫЕ', 'МОДЕЛЬ', 'ПИЛОТ', 'РЕЗУЛЬТАТ']
</script>

<template>
  <div class="pilots-page">
    <div class="section-head">
      <div>
        <div class="eyebrow">ПИЛОТЫ / KPI</div>
        <h1>Пилоты<br />в работе.</h1>
      </div>
      <p>Прозрачные этапы.<br />Измеримый бизнес-результат.</p>
    </div>

    <section v-for="pilot in pilots" :key="pilot.id" class="pilot-page">
      <div class="pilot-heading">
        <div class="eyebrow">ПИЛОТ / {{ pilot.id.toUpperCase() }}</div>
        <span class="status" :class="{ success: pilot.status === 'confirmed', warn: pilot.status === 'failed' }">
          {{ statusLabel[pilot.status].toUpperCase() }}
        </span>
      </div>

      <div class="pilot-overview">
        <article class="pilot-main white-panel">
          <div class="panel-head">
            <span>ПОДТВЕРЖДЕНИЕ РЕЗУЛЬТАТА</span>
            <b>{{ progressByStatus[pilot.status] }}%</b>
          </div>
          <h2>{{ pilot.status === 'confirmed' ? 'Результат подтверждён.' : 'Пилот в работе.' }}</h2>
          <div class="giant-progress">
            <span :style="{ width: `${progressByStatus[pilot.status]}%` }" />
          </div>
          <div class="milestones">
            <div
              v-for="(milestone, index) in milestones"
              :key="milestone"
              :class="{ done: index < progressByStatus[pilot.status] / 25 }"
            >
              <i />
              <span>{{ String(index + 1).padStart(2, '0') }}<br />{{ milestone }}</span>
            </div>
          </div>
        </article>

        <article class="kpi-panel dark-panel">
          <span>КЛЮЧЕВОЙ KPI</span>
          <b>{{ effects[pilot.id] || 'KPI' }}</b>
          <p>{{ pilot.kpi }}</p>
          <small>ЦЕЛЬ ЗАФИКСИРОВАНА СТОРОНАМИ</small>
        </article>
      </div>

      <div class="pilot-log">
        <div>
          <span>ТЕКУЩИЙ СТАТУС</span>
          <h3>{{ statusLabel[pilot.status] }}</h3>
          <p>
            {{ pilot.status === 'awaiting_confirm'
              ? 'Отчёт отправлен. Заказчик проверяет достижение KPI.'
              : pilot.status === 'confirmed'
                ? 'Результат принят, ключ категории выдан.'
                : pilot.status === 'failed'
                  ? 'Результат не подтверждён. Уточните план пилота с заказчиком.'
                  : 'Пилот выполняется по согласованному плану.' }}
          </p>
        </div>
      </div>

      <button
        v-if="pilot.status === 'active'"
        class="wide-action"
        type="button"
        @click="keys.submitPilot(pilot.id)"
      >
        ОТПРАВИТЬ НА ПОДТВЕРЖДЕНИЕ
        <span>ЗАГРУЗИТЬ ОТЧЁТ</span>
        <UiPixelIcon name="arrow" />
      </button>
      <NuxtLink v-else-if="pilot.status === 'confirmed'" class="wide-action" to="/developer/keys">
        ПЕРЕЙТИ К КЛЮЧАМ
        <span>РЕЗУЛЬТАТ ПОДТВЕРЖДЁН</span>
        <UiPixelIcon name="key" />
      </NuxtLink>
    </section>

    <p v-if="!pilots.length" class="pilots-empty">Пилотов пока нет.</p>
  </div>
</template>

<style scoped>
.pilot-page {
  margin-bottom: 64px;
}

.pilot-heading {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 20px;
  margin: 30px 0 12px;
}

.pilot-heading .eyebrow {
  margin: 0 auto 0 0;
}

.kpi-panel p {
  overflow-wrap: anywhere;
}

.pilots-empty {
  padding: 28px;
  border: 1px solid var(--ink);
  border-radius: 15px;
  color: #686865;
}
</style>
