<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const keys = useKeysStore()
const tasks = useTasksStore()
const message = ref('')

const pilots = computed(() => keys.pilots)

function taskTitle(taskId: string) {
  return tasks.byId(taskId)?.title || taskId
}

function confirmPilot(pilotId: string) {
  message.value = ''
  const result = keys.grantFromPilot(pilotId)
  if (!result) {
    message.value = 'Не удалось подтвердить пилот'
    return
  }
  message.value = `KPI подтверждён. Выдан ключ на боль «${result.key.painLabel}» · ${result.key.daysLeft} дн.`
}
</script>

<template>
  <div>
    <p class="eyebrow">Пилоты</p>
    <h1 class="display">Проверка решений</h1>
    <p v-if="message" class="badge badge--ok" style="margin-bottom: 16px">{{ message }}</p>

    <div class="stack">
      <article v-for="p in pilots" :key="p.id" class="panel">
        <div class="row" style="justify-content: space-between; margin-bottom: 12px">
          <strong>{{ taskTitle(p.taskId) }}</strong>
          <span class="badge">{{ p.status }}</span>
        </div>
        <p class="muted">Исполнитель: {{ p.developerId }}</p>
        <p style="margin: 12px 0"><strong>KPI:</strong> {{ p.kpi }}</p>
        <button
          v-if="p.status === 'awaiting_confirm' || p.status === 'active'"
          class="btn"
          type="button"
          @click="confirmPilot(p.id)"
        >
          Подтвердить результат →
        </button>
        <p v-else-if="p.status === 'confirmed'" class="badge badge--ok">Результат подтверждён</p>
      </article>
      <p v-if="!pilots.length" class="muted">Активных пилотов нет.</p>
    </div>
  </div>
</template>
