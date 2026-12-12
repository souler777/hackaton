<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Подходящие разработчики — Ключ' })

const route = useRoute()
const router = useRouter()
const tasks = useTasksStore()
const toast = useToast()

const loading = ref(true)
const matchesLoading = ref(false)
const taskId = ref(typeof route.query.taskId === 'string' ? route.query.taskId : '')

const open = computed(() => tasks.items.filter((t) => ['published', 'matching', 'in_pilot'].includes(t.status)))
const matches = computed(() => (taskId.value ? tasks.matches[taskId.value] || [] : []))
const current = computed(() => tasks.byId(taskId.value))

async function select(id: string) {
  taskId.value = id
  router.replace({ query: { taskId: id } })
  if (tasks.matches[id]) return
  matchesLoading.value = true
  try {
    await tasks.fetchMatches(id)
  } catch (e) {
    toast.error(e)
  } finally {
    matchesLoading.value = false
  }
}

onMounted(async () => {
  try {
    await tasks.fetchAll(true)
    const first = open.value.find((t) => t.id === taskId.value) || open.value[0]
    if (first) await select(first.id)
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="page">
    <UiHero
      eyebrow="AI / Подбор"
      icon="search"
      :title="'Подходящие\nразработчики'"
      :sub="current ? `${matches.length} ${plural(matches.length, ['специалист', 'специалиста', 'специалистов'])} с проверенными компетенциями под «${current.title}».` : 'Подбор по подтверждённым пилотам, кейсам и компетенциям — не по отзывам.'"
    />

    <UiSkeleton v-if="loading" :rows="3" :height="92" />

    <template v-else-if="open.length">
      <div class="chips">
        <button v-for="t in open" :key="t.id" type="button" class="chip" :class="{ 'is-active': t.id === taskId }" @click="select(t.id)">
          <UiIcon v-if="t.id === taskId" name="check" :size="14" />
          {{ t.title.length > 34 ? `${t.title.slice(0, 34)}…` : t.title }}
        </button>
      </div>

      <UiSkeleton v-if="matchesLoading" :rows="3" :height="92" />
      <div v-else-if="matches.length" :key="taskId" class="stack stagger">
        <DomainMatchRow v-for="(m, i) in matches" :key="m.developerId" :match="m" :task-id="taskId" :index="i" />
      </div>
      <UiEmpty v-else title="Подходящих пока нет" text="Как только появятся разработчики с подтверждённым опытом по этой боли — они будут здесь." icon="search" />
    </template>

    <UiEmpty v-else title="Нет опубликованных задач" text="Подбор запускается после публикации ТЗ." icon="doc">
      <NuxtLink to="/entrepreneur/tasks/new" class="btn">Создать задачу</NuxtLink>
    </UiEmpty>
  </div>
</template>
