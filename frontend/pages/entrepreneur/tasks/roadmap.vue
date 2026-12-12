<script setup lang="ts">
import { roadmapSteps } from '~/mocks/ai'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const router = useRouter()
const tasks = useTasksStore()

const stepIndex = ref(0)
const maxReached = ref(0)
const publishError = ref('')

const taskId = computed(() => String(route.query.id || tasks.draftId || ''))
const task = computed(() => tasks.byId(taskId.value))
const current = computed(() => roadmapSteps[stepIndex.value])

const form = reactive({
  title: '',
  industry: '',
  pain: '',
  constraints: '',
  expectedResult: '',
  kpi: '',
})

const fieldValue = computed({
  get() {
    const key = current.value.key
    if (key === 'problem') return form.title
    if (key === 'pains') return form.pain
    if (key === 'constraints') return form.constraints
    if (key === 'kpi') return form.kpi
    return form.expectedResult
  },
  set(v: string) {
    const key = current.value.key
    if (key === 'problem') form.title = v
    else if (key === 'pains') form.pain = v
    else if (key === 'constraints') form.constraints = v
    else if (key === 'kpi') form.kpi = v
    else form.expectedResult = v
  },
})

const charCount = computed(() => fieldValue.value.length)
const enoughDetails = computed(() => charCount.value >= 40)

watch(
  task,
  (t) => {
    if (!t) return
    form.title = t.title
    form.industry = t.industry
    form.pain = t.pain
    form.constraints = t.constraints
    form.expectedResult = t.expectedResult
    form.kpi = t.kpi
  },
  { immediate: true },
)

watch(
  () => route.query.step,
  (s) => {
    const n = Number(s)
    if (!Number.isFinite(n)) return
    const idx = Math.min(Math.max(n - 1, 0), roadmapSteps.length - 1)
    maxReached.value = Math.max(maxReached.value, idx)
    stepIndex.value = idx
  },
  { immediate: true },
)

function syncStepQuery() {
  router.replace({
    query: { ...route.query, id: taskId.value, step: String(stepIndex.value + 1) },
  })
}

onMounted(async () => {
  if (!tasks.loaded) await tasks.fetchAll()
  if (!taskId.value || !tasks.byId(taskId.value)) {
    const created = await tasks.createDraft()
    await navigateTo(`/entrepreneur/tasks/roadmap?id=${created.id}&step=1`, { replace: true })
    return
  }
  syncStepQuery()
})

async function saveStep() {
  if (!taskId.value) return
  await tasks.updateTask(taskId.value, { ...form })
  await tasks.runAiReview(taskId.value)
}

async function goTo(index: number) {
  await saveStep()
  stepIndex.value = index
  maxReached.value = Math.max(maxReached.value, index)
  syncStepQuery()
}

async function next() {
  await saveStep()
  if (stepIndex.value < roadmapSteps.length - 1) {
    await goTo(stepIndex.value + 1)
    return
  }
  await publish(false)
}

async function prev() {
  if (stepIndex.value === 0) {
    await navigateTo('/entrepreneur/tasks/new')
    return
  }
  await goTo(stepIndex.value - 1)
}

async function publish(force = false) {
  await saveStep()
  publishError.value = ''
  const res = await tasks.publish(taskId.value, force)
  if (!res.ok && res.reason === 'unrealistic') {
    publishError.value = 'AI: ТЗ нереалистично. Исправьте KPI/боль или опубликуйте принудительно.'
    return
  }
  if (res.ok) await navigateTo(`/entrepreneur/tasks/${taskId.value}`)
}
</script>

<template>
  <section v-if="task" class="brief-page">
    <div class="page-title">
      <div class="eyebrow">КОНСТРУКТОР ТЗ / AI</div>
      <h1>Сформулируем<br />точную задачу.</h1>
    </div>

    <nav class="stepper" aria-label="Шаги конструктора ТЗ">
      <button
        v-for="(step, index) in roadmapSteps"
        :key="step.key"
        type="button"
        :class="{ active: index === stepIndex, done: index < stepIndex }"
        :disabled="index > Math.max(stepIndex, maxReached)"
        :aria-current="index === stepIndex ? 'step' : undefined"
        @click="goTo(index)"
      >
        <b>{{ String(index + 1).padStart(2, '0') }}</b>
        <span>{{ step.label }}</span>
      </button>
    </nav>

    <div class="brief-workspace">
      <section class="question-panel">
        <span class="question-index">
          {{ String(stepIndex + 1).padStart(2, '0') }} / {{ String(roadmapSteps.length).padStart(2, '0') }}
        </span>
        <h2>{{ current.question }}</h2>
        <p>{{ current.subtitle }}</p>

        <div v-if="current.key === 'problem'" class="brief-fields">
          <div class="field">
            <label for="task-title">Название задачи</label>
            <input id="task-title" v-model="form.title" maxlength="1000" placeholder="Авторазбор претензий" />
          </div>
          <div class="field">
            <label for="task-industry">Отрасль</label>
            <input id="task-industry" v-model="form.industry" maxlength="200" placeholder="Ритейл" />
          </div>
        </div>
        <template v-else>
          <textarea
            v-model="fieldValue"
            maxlength="1000"
            rows="6"
            :placeholder="current.placeholder"
          />
          <div class="input-meta">
            <span>{{ charCount }} / 1000</span>
            <span class="status" :class="{ success: enoughDetails }">
              {{ enoughDetails ? 'ДОСТАТОЧНО ДЕТАЛЕЙ' : 'ДОБАВЬТЕ ДЕТАЛЕЙ' }}
            </span>
          </div>
        </template>
      </section>

      <aside class="ai-hint">
        <UiPixelIcon name="spark" />
        <span>AI / ПОДСКАЗКА</span>
        <h3>{{ current.aiTitle }}</h3>
        <span v-if="task.unrealistic && stepIndex === roadmapSteps.length - 1" class="status warn">
          ВЕРДИКТ: НЕРЕАЛИСТИЧНО
        </span>
        <p>{{ current.aiBody }}</p>
        <ul v-if="stepIndex === roadmapSteps.length - 1 && task.aiFlags.length" class="hint-list">
          <li v-for="hint in task.aiFlags" :key="hint">{{ hint }}</li>
        </ul>
        <div class="hint-tags">
          <i v-for="tag in current.tags" :key="tag">{{ tag }}</i>
        </div>
      </aside>
    </div>

    <div class="brief-actions">
      <button type="button" @click="prev">← НАЗАД</button>
      <div class="brief-actions__next">
        <button
          v-if="stepIndex === roadmapSteps.length - 1"
          class="back-btn"
          type="button"
          @click="publish(true)"
        >
          ОПУБЛИКОВАТЬ ВСЁ РАВНО
        </button>
        <button class="primary-btn" type="button" @click="next">
          {{ stepIndex === roadmapSteps.length - 1 ? 'ЗАПУСТИТЬ AI-АНАЛИЗ' : 'СЛЕДУЮЩИЙ ШАГ' }}
          <UiPixelIcon name="arrow" :size="18" />
        </button>
      </div>
    </div>
    <p v-if="publishError" class="status warn publish-error">{{ publishError }}</p>
  </section>
</template>

<style scoped>
.brief-fields {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(180px, .5fr);
  gap: 12px;
  margin-top: 24px;
}

.brief-fields input {
  background: #eeeeeb;
}

.question-panel textarea {
  resize: vertical;
}

.ai-hint .status {
  margin-bottom: 18px;
}

.hint-list {
  margin: 18px 0 0;
  padding-left: 17px;
  color: #999;
  font-size: 12px;
  line-height: 1.6;
}

.brief-actions__next {
  display: flex;
  align-items: center;
  gap: 10px;
}

.publish-error {
  margin-top: 18px;
  white-space: normal;
  line-height: 1.5;
}

@media (max-width: 700px) {
  .brief-fields {
    grid-template-columns: 1fr;
  }

  .brief-actions,
  .brief-actions__next {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
