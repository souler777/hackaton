<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
const keys = useKeysStore()
const progress = ref(68)

const pilots = computed(() => keys.pilots.filter((p) => p.status !== 'failed'))

function confirm(id: string) {
  keys.grantFromPilot(id)
  progress.value = 100
}
</script>

<template>
  <section class="pilot-page">
    <div class="section-head">
      <div>
        <div class="eyebrow">ПИЛОТЫ</div>
        <h1>Пилоты<br />в работе.</h1>
      </div>
      <span class="status">{{ pilots.length }} АКТИВНЫХ</span>
    </div>

    <div v-for="p in pilots" :key="p.id" class="pilot-overview" style="margin-bottom: 16px">
      <article class="pilot-main white-panel">
        <div class="panel-head">
          <span>{{ p.id.toUpperCase() }}</span>
          <b>{{ progress }}%</b>
        </div>
        <h2>KPI: {{ p.kpi || '—' }}</h2>
        <div class="giant-progress"><span :style="{ width: `${progress}%` }" /></div>
        <div class="milestones">
          <div v-for="(m, i) in ['ДАННЫЕ', 'МОДЕЛЬ', 'ПИЛОТ', 'РЕЗУЛЬТАТ']" :key="m" :class="{ done: i < progress / 25 }">
            <i />
            <span>0{{ i + 1 }}<br />{{ m }}</span>
          </div>
        </div>
      </article>
      <article class="kpi-panel dark-panel">
        <span>СТАТУС</span>
        <b>{{ p.status }}</b>
        <p>task {{ p.taskId }}</p>
        <button
          v-if="p.status === 'awaiting_confirm' || p.status === 'active'"
          class="primary-btn"
          style="margin-top: 20px"
          type="button"
          @click="confirm(p.id)"
        >
          ПОДТВЕРДИТЬ KPI
        </button>
      </article>
    </div>
  </section>
</template>
