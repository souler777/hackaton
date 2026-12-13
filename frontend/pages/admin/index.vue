<script setup lang="ts">
definePageMeta({ layout: 'admin' })

type CaseRow = {
  id: string
  type: 'demo' | 'chat'
  pilotId: string
  title: string
  riskFill?: number
  priority: 'normal' | 'high' | 'critical'
  status: 'queued' | 'in_progress'
}

const cases = ref<CaseRow[]>([
  {
    id: 'mod-1',
    type: 'demo',
    pilotId: 'pilot-1',
    title: 'Демо: классификатор претензий',
    priority: 'high',
    status: 'queued',
  },
  {
    id: 'mod-2',
    type: 'chat',
    pilotId: 'pilot-2',
    title: 'Чат пилота · риск 62%',
    riskFill: 62,
    priority: 'normal',
    status: 'queued',
  },
  {
    id: 'mod-3',
    type: 'chat',
    pilotId: 'pilot-3',
    title: 'Чат · critical lexicon',
    riskFill: 100,
    priority: 'critical',
    status: 'in_progress',
  },
])

async function load() {
  const { api, getTokens } = useApi()
  if (!getTokens().accessToken) return
  try {
    const list = await api<CaseRow[]>('/admin/moderation/cases', {
      query: { status: 'queued' },
    })
    if (Array.isArray(list) && list.length) cases.value = list as CaseRow[]
  } catch {
    /* keep mock queue until API ready */
  }
}

onMounted(() => {
  void load()
})
</script>

<template>
  <div>
    <p class="eyebrow">SUPPORT / MODERATION</p>
    <h1 class="display">Очередь проверки</h1>
    <p class="lead" style="margin-top: 16px">
      Демки до предпринимателя — только после AI и вашего approve. Чаты попадают сюда при
      riskFill ≥ 60% или critical-словах (без поллинга с клиента).
    </p>

    <div class="stack" style="margin-top: 40px">
      <article v-for="c in cases" :key="c.id" class="panel" style="display: flex; justify-content: space-between; gap: 16px; align-items: center; flex-wrap: wrap">
        <div>
          <span class="badge" :class="c.priority === 'critical' ? 'badge--danger' : ''">
            {{ c.type === 'demo' ? 'DEMO' : 'CHAT' }} · {{ c.priority }}
          </span>
          <h3 style="margin: 12px 0 6px; font-size: 1.4rem">{{ c.title }}</h3>
          <p class="muted" style="margin: 0">
            {{ c.pilotId }}
            <template v-if="c.riskFill != null"> · risk {{ c.riskFill }}%</template>
            · {{ c.status }}
          </p>
        </div>
        <NuxtLink class="btn" :to="`/admin/cases/${c.id}`">Открыть →</NuxtLink>
      </article>
    </div>
  </div>
</template>
