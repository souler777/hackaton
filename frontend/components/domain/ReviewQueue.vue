<script setup lang="ts">
import type { CodeReview } from '~/types/models'

/**
 * Projects sent to the AI code review: one row per project, live progress while they wait or run.
 * Emits `finished` when a review is done, so the page can refresh the skills.
 */
const props = withDefaults(defineProps<{ compact?: boolean; limit?: number }>(), { compact: false, limit: 20 })
const emit = defineEmits<{ finished: [review: CodeReview] }>()

const dev = useDeveloperStore()
const toast = useToast()
const retrying = ref('')
let timer: ReturnType<typeof setTimeout> | null = null

const ACTIVE = ['queued', 'fetching', 'analyzing', 'reviewing']

/** one row per project: the latest attempt wins (an old failed run of the same repo is hidden) */
const rows = computed(() => {
  const seen = new Set<string>()
  const out: CodeReview[] = []
  for (const r of dev.reviews) {
    const key = `${r.source}:${(r.repoUrl || r.name).toLowerCase()}`
    if (seen.has(key)) continue
    seen.add(key)
    out.push(r)
  }
  return out.slice(0, props.limit)
})
const active = computed(() => rows.value.filter((r) => ACTIVE.includes(r.status)))

async function poll() {
  const before = new Map(active.value.map((r) => [r.id, r.status]))
  await Promise.allSettled(active.value.map((r) => dev.fetchReview(r.id)))
  for (const [id] of before) {
    const now = dev.reviews.find((r) => r.id === id)
    if (now?.status === 'done') {
      toast.ok(`«${now.name}» проверен: ${now.overallScore}/100`)
      emit('finished', now)
    } else if (now?.status === 'failed') toast.error(`«${now.name}»: ${now.error || 'проверка не удалась'}`)
  }
  schedule()
}

function schedule() {
  if (timer) clearTimeout(timer)
  timer = active.value.length ? setTimeout(poll, 3000) : null
}

watch(() => active.value.length, schedule)
onMounted(async () => {
  if (!dev.reviews.length) await dev.fetchReviews().catch(() => undefined)
  schedule()
})
onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
})

async function retry(r: CodeReview) {
  if (!r.repoUrl) return
  retrying.value = r.id
  try {
    await dev.startGithubReview(r.repoUrl)
    dev.reviews = dev.reviews.filter((x) => x.id !== r.id)
  } catch (e) {
    toast.error(e)
  } finally {
    retrying.value = ''
  }
}

function stageText(r: CodeReview) {
  if (r.status === 'queued') return r.stage || 'В очереди'
  return r.stage || 'Проверяем'
}
</script>

<template>
  <div class="rq">
    <p v-if="!rows.length" class="small muted" style="margin: 0">Проверок пока не было.</p>
    <TransitionGroup name="list" tag="ul" class="rq__list">
      <li v-for="r in rows" :key="r.id" class="rq__row" :class="`is-${r.status}`">
        <span class="rq__icon"><UiIcon :name="r.source === 'github' ? 'github' : 'doc'" :size="18" /></span>
        <div class="rq__body">
          <strong class="rq__name">{{ r.name }}</strong>
          <p v-if="ACTIVE.includes(r.status)" class="small muted rq__sub">
            <span class="dot dot--live text-accent" /> {{ stageText(r) }}
          </p>
          <p v-else-if="r.status === 'failed'" class="small rq__sub" style="color: var(--danger)">{{ r.error || 'Проверка не удалась' }}</p>
          <p v-else class="small muted rq__sub">{{ shortDate(r.finishedAt || r.createdAt) }} · {{ r.source === 'github' ? 'GitHub' : 'архив' }} · {{ LEVEL[r.level || ''] || '' }}</p>
          <div v-if="ACTIVE.includes(r.status)" class="bar rq__bar"><span :style="{ width: `${Math.max(4, r.progress)}%` }" /></div>
        </div>
        <NuxtLink v-if="r.status === 'done'" :to="`/reviews/${r.id}`" class="pill pill--accent" title="Открыть подробный отчёт">
          {{ r.overallScore }} / 100 · отчёт →
        </NuxtLink>
        <button
          v-else-if="r.status === 'failed' && r.repoUrl"
          type="button"
          class="btn btn--grey btn--sm"
          :class="{ 'is-loading': retrying === r.id }"
          @click="retry(r)"
        >
          Повторить
        </button>
        <span v-else-if="r.status === 'failed'" class="pill pill--danger">Ошибка</span>
        <span v-else class="pill pill--solid">{{ r.status === 'queued' ? 'В очереди' : `${r.progress}%` }}</span>
      </li>
    </TransitionGroup>
    <p v-if="active.length && !compact" class="small muted" style="margin: 10px 0 0">
      Проверка идёт в фоне: можно закрыть страницу или добавить ещё проекты. Обычно 3–5 минут на проект.
    </p>
  </div>
</template>

<style scoped>
.rq__list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.rq__row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 14px;
  background: var(--surface-2);
}

.rq__row.is-failed {
  background: var(--danger-soft);
}

.rq__icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: #fff;
  color: var(--accent);
}

.rq__body {
  flex: 1;
  min-width: 0;
}

.rq__name {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rq__sub {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 2px 0 0;
  overflow-wrap: anywhere;
}

.rq__bar {
  margin-top: 8px;
  height: 4px;
}
</style>
