<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'В работе — Ключ' })

const pilots = usePilotsStore()
const tasks = useTasksStore()
const names = useDevNames()
const loading = ref(true)
const selected = ref('')

onMounted(async () => {
  try {
    await Promise.all([pilots.fetchAll(), tasks.fetchAll(true)])
    names.load(pilots.items.map((p) => p.developerId))
    selected.value = (pilots.running[0] || pilots.items[0])?.id || ''
  } catch (e) {
    useToast().error(e)
  } finally {
    loading.value = false
  }
})

const current = computed(() => pilots.byId(selected.value))

// a new work started or its status changed on the other side — show it without a reload
const tick = useSyncTick()
let known = new Set<string>()
watch(
  () => pilots.items.map((p) => p.id),
  (ids) => {
    // a work that just started on the other side opens by itself
    const fresh = ids.find((x) => !known.has(x))
    if (known.size && fresh) selected.value = fresh
    else if (!selected.value && ids.length) selected.value = (pilots.running[0] || pilots.items[0]).id
    known = new Set(ids)
  },
)
watch(tick, () => pilots.fetchAll().catch(() => undefined))
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="160" />
    <template v-else-if="pilots.items.length">
      <div v-if="pilots.items.length > 1" class="chips">
        <button v-for="p in pilots.items" :key="p.id" type="button" class="chip" :class="{ 'is-active': p.id === selected }" @click="selected = p.id">
          <span class="dot" :style="{ color: p.status === 'confirmed' ? '#23a35f' : p.status === 'failed' ? '#d23434' : '#6d97ff' }" />
          {{ (tasks.byId(p.taskId)?.title || 'Работа').slice(0, 30) }}
        </button>
      </div>
      <Transition name="swap" mode="out-in">
        <DomainPilotCard
          v-if="current"
          :key="current.id"
          :pilot="current"
          role="entrepreneur"
          :title="tasks.byId(current.taskId)?.title || 'Работа'"
          :counterpart="names.name(current.developerId)"
        />
      </Transition>
    </template>
    <template v-else>
      <UiHero eyebrow="В работе" :title="'Пока ничего\nне в работе.'" sub="Работа начинается из переписки с исполнителем." icon="bolt" size="md" />
      <UiEmpty title="Как начать работу" text="Опубликуйте задачу → напишите подходящему исполнителю → договоритесь в чате → нажмите «Начать работу»." icon="bolt">
        <NuxtLink to="/entrepreneur/developers" class="btn">К подбору исполнителей</NuxtLink>
      </UiEmpty>
    </template>
  </div>
</template>
