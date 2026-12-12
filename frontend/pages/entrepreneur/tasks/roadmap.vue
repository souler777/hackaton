<script setup lang="ts">
import { roadmapSteps } from '~/mocks/ai'
import RoadmapStepper from '~/components/domain/task/RoadmapStepper.vue'
import AiHintPanel from '~/components/domain/task/AiHintPanel.vue'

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

onMounted(() => {
  if (!taskId.value || !tasks.byId(taskId.value)) {
    const created = tasks.createDraft()
    navigateTo(`/entrepreneur/tasks/roadmap?id=${created.id}&step=1`, { replace: true })
    return
  }
  syncStepQuery()
})

function saveStep() {
  if (!taskId.value) return
  tasks.updateTask(taskId.value, { ...form })
  tasks.runAiReview(taskId.value)
}

function goTo(index: number) {
  saveStep()
  stepIndex.value = index
  maxReached.value = Math.max(maxReached.value, index)
  syncStepQuery()
}

function next() {
  saveStep()
  if (stepIndex.value < roadmapSteps.length - 1) {
    goTo(stepIndex.value + 1)
    return
  }
  publish(false)
}

function prev() {
  if (stepIndex.value === 0) {
    navigateTo('/entrepreneur/tasks/new')
    return
  }
  goTo(stepIndex.value - 1)
}

function publish(force = false) {
  saveStep()
  publishError.value = ''
  const res = tasks.publish(taskId.value, force)
  if (!res.ok && res.reason === 'unrealistic') {
    publishError.value = 'AI: ТЗ нереалистично. Исправьте KPI/боль или опубликуйте принудительно.'
    return
  }
  if (res.ok) navigateTo(`/entrepreneur/tasks/${taskId.value}`)
}
</script>

<template>
  <div v-if="task" class="ctor">
    <p class="eyebrow">Конструктор ТЗ / AI</p>
    <h1 class="display">Сформулируем<br />точную задачу.</h1>

    <RoadmapStepper
      :steps="roadmapSteps"
      :current-index="stepIndex"
      :max-reached="maxReached"
      @select="goTo"
    />

    <div class="ctor__grid">
      <section class="ctor__card">
        <p class="ctor__step">
          {{ String(stepIndex + 1).padStart(2, '0') }} / {{ String(roadmapSteps.length).padStart(2, '0') }}
        </p>
        <h2 class="ctor__q">{{ current.question }}</h2>
        <p class="ctor__sub">{{ current.subtitle }}</p>

        <div v-if="current.key === 'problem'" class="ctor__fields">
          <div class="field">
            <label>Название задачи</label>
            <input v-model="form.title" maxlength="1000" placeholder="Авторазбор претензий" />
          </div>
          <div class="field">
            <label>Отрасль</label>
            <input v-model="form.industry" maxlength="200" placeholder="ритейл" />
          </div>
        </div>
        <div v-else class="ctor__answer">
          <textarea
            v-model="fieldValue"
            maxlength="1000"
            :placeholder="current.placeholder"
          />
          <div class="ctor__meta">
            <span>{{ charCount }} / 1000</span>
            <span class="ctor__enough" :class="{ 'ctor__enough--on': enoughDetails }">
              {{ enoughDetails ? 'Достаточно деталей' : 'Добавьте деталей' }}
            </span>
          </div>
        </div>
      </section>

      <AiHintPanel
        :title="current.aiTitle"
        :body="current.aiBody"
        :tags="current.tags"
        :hints="stepIndex === roadmapSteps.length - 1 ? task.aiFlags : []"
        :unrealistic="task.unrealistic && stepIndex === roadmapSteps.length - 1"
      />
    </div>

    <div class="ctor__actions">
      <button class="ctor__back" type="button" @click="prev">← Назад</button>
      <div class="row">
        <button
          v-if="stepIndex === roadmapSteps.length - 1"
          class="btn btn--ghost"
          type="button"
          @click="publish(true)"
        >
          Опубликовать всё равно
        </button>
        <button class="btn ctor__next" type="button" @click="next">
          {{ stepIndex === roadmapSteps.length - 1 ? 'Опубликовать' : 'Следующий шаг' }}
          <span aria-hidden="true">→</span>
        </button>
      </div>
    </div>
    <p v-if="publishError" class="badge badge--warn" style="margin-top: 16px">{{ publishError }}</p>
  </div>
</template>

<style scoped>
.ctor__grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 295px;
  gap: 12px;
  margin-top: 30px;
  align-items: start;
}

.ctor__card {
  background: #f5f5f2;
  color: #111;
  min-height: 430px;
  padding: 32px 35px 28px;
  border-radius: 0;
}

.ctor__step {
  margin: 0 0 28px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.ctor__q {
  margin: 0 0 10px;
  font-size: clamp(1.5rem, 3vw, 2.25rem);
  font-weight: 600;
  letter-spacing: -0.04em;
}

.ctor__sub {
  margin: 0 0 24px;
  color: #666;
  font-size: 12px;
}

.ctor__fields .field label {
  color: #666;
}

.ctor__fields input {
  background: #e8e8e4;
  border-color: #ccc;
  color: #111;
}

.ctor__answer textarea {
  width: 100%;
  min-height: 164px;
  padding: 17px 19px;
  border: 1px solid #ccc;
  border-radius: 0;
  background: #e8e8e4;
  color: #111;
  font-size: 16px;
  line-height: 1.6;
  resize: vertical;
}

.ctor__meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 16px;
  color: #666;
  font-size: 9px;
  font-weight: 700;
}

.ctor__enough {
  padding: 6px 14px;
  border: 1px solid #999;
  border-radius: 99px;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.ctor__enough--on {
  border-color: #91a969;
  color: #476314;
}

.ctor__actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 28px;
  gap: 16px;
  flex-wrap: wrap;
}

.ctor__back {
  border: 0;
  background: transparent;
  color: #f5f5f2;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  cursor: pointer;
}

.ctor__next {
  text-transform: uppercase;
  letter-spacing: 0.04em;
  gap: 10px;
}

@media (max-width: 960px) {
  .ctor__grid {
    grid-template-columns: 1fr;
  }
}
</style>
