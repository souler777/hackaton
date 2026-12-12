<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Пилоты — Ключ' })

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
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="160" />
    <template v-else-if="pilots.items.length">
      <div v-if="pilots.items.length > 1" class="chips">
        <button v-for="p in pilots.items" :key="p.id" type="button" class="chip" :class="{ 'is-active': p.id === selected }" @click="selected = p.id">
          <span class="dot" :style="{ color: p.status === 'confirmed' ? '#23a35f' : p.status === 'failed' ? '#d23434' : '#6d97ff' }" />
          {{ (tasks.byId(p.taskId)?.title || 'Пилот').slice(0, 30) }}
        </button>
      </div>
      <Transition name="swap" mode="out-in">
        <DomainPilotCard
          v-if="current"
          :key="current.id"
          :pilot="current"
          role="entrepreneur"
          :title="tasks.byId(current.taskId)?.title || 'Пилот'"
          :counterpart="names.name(current.developerId)"
        />
      </Transition>
    </template>
    <template v-else>
      <UiHero eyebrow="Пилоты" :title="'Пилотов\nпока нет.'" sub="Пилот запускается после рокировки с разработчиком из подборки." icon="bolt" />
      <UiEmpty title="Как запустить пилот" text="Опубликуйте задачу → выберите разработчика → пройдите рокировку ролей → запустите пилот с KPI." icon="bolt">
        <NuxtLink to="/entrepreneur/developers" class="btn">К подборке</NuxtLink>
      </UiEmpty>
    </template>
  </div>
</template>
