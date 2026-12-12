<script setup lang="ts">
import { aiHintsByStep, type RoadmapStep } from '~/mocks/ai'
import AiHintPanel from '~/components/domain/task/AiHintPanel.vue'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const tasks = useTasksStore()

const steps: { key: RoadmapStep; label: string; field: keyof typeof form }[] = [
  { key: 'problem', label: 'Проблема', field: 'title' },
  { key: 'pains', label: 'Боли', field: 'pain' },
  { key: 'constraints', label: 'Ограничения', field: 'constraints' },
  { key: 'result', label: 'Результат', field: 'expectedResult' },
  { key: 'kpi', label: 'KPI', field: 'kpi' },
]

const stepIndex = ref(0)
const publishError = ref('')

const taskId = computed(() => String(route.query.id || tasks.draftId || ''))
const task = computed(() => tasks.byId(taskId.value))

const form = reactive({
  title: '',
  industry: '',
  pain: '',
  constraints: '',
  expectedResult: '',
  kpi: '',
})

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

const current = computed(() => steps[stepIndex.value])
const hints = computed(() => aiHintsByStep[current.value.key])

onMounted(() => {
  if (!taskId.value) {
    const created = tasks.createDraft()
    navigateTo(`/entrepreneur/tasks/roadmap?id=${created.id}`, { replace: true })
  }
})

function saveStep() {
  if (!taskId.value) return
  tasks.updateTask(taskId.value, { ...form })
  tasks.runAiReview(taskId.value)
}

function next() {
  saveStep()
  if (stepIndex.value < steps.length - 1) stepIndex.value += 1
}

function prev() {
  saveStep()
  if (stepIndex.value > 0) stepIndex.value -= 1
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
  <div v-if="task">
    <p class="eyebrow">Roadmap ТЗ · шаг {{ stepIndex + 1 }} / {{ steps.length }}</p>
    <h1 class="display">{{ current.label }}</h1>

    <div class="roadmap-layout">
      <div class="panel stack">
        <div v-if="current.key === 'problem'" class="stack">
          <div class="field">
            <label>Название задачи</label>
            <input v-model="form.title" placeholder="Авторазбор претензий" />
          </div>
          <div class="field">
            <label>Отрасль</label>
            <input v-model="form.industry" placeholder="ритейл" />
          </div>
        </div>
        <div v-else-if="current.key === 'pains'" class="field">
          <label>Боль</label>
          <textarea v-model="form.pain" placeholder="Что болит прямо сейчас?" />
        </div>
        <div v-else-if="current.key === 'constraints'" class="field">
          <label>Ограничения</label>
          <textarea v-model="form.constraints" placeholder="Срок, бюджет, доступы…" />
        </div>
        <div v-else-if="current.key === 'result'" class="field">
          <label>Ожидаемый результат</label>
          <textarea v-model="form.expectedResult" placeholder="Артефакт пилота" />
        </div>
        <div v-else class="field">
          <label>KPI успеха</label>
          <textarea v-model="form.kpi" placeholder="accuracy ≥ 80% на 50 кейсах" />
        </div>

        <div class="row" style="justify-content: space-between">
          <button class="btn btn--ghost" type="button" :disabled="stepIndex === 0" @click="prev">
            ← Назад
          </button>
          <button
            v-if="stepIndex < steps.length - 1"
            class="btn"
            type="button"
            @click="next"
          >
            Далее →
          </button>
          <div v-else class="row">
            <button class="btn btn--ghost" type="button" @click="publish(true)">
              Опубликовать всё равно
            </button>
            <button class="btn" type="button" @click="publish(false)">Опубликовать →</button>
          </div>
        </div>
        <p v-if="publishError" class="badge badge--warn">{{ publishError }}</p>
      </div>

      <AiHintPanel
        :hints="hints"
        :unrealistic="task.unrealistic"
        :title="task.aiFlags.length ? `AI · ${task.aiFlags.join(', ')}` : 'AI-помощник'"
      />
    </div>
  </div>
</template>
