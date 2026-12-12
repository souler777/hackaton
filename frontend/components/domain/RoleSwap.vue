<script setup lang="ts">
import type { RoleSwap, RoleSwapSide, Task } from '~/types/models'

/**
 * Role swap before a pilot: the entrepreneur answers as the developer, the developer as the business owner.
 * Both must pass (server verdict) before POST /pilots.
 */
const props = defineProps<{ swapId: string; side: RoleSwapSide }>()

const toast = useToast()
const pilots = usePilotsStore()
const tasks = useTasksStore()
const names = useDevNames()

const swap = ref<RoleSwap | null>(null)
const task = ref<Task | null>(null)
const loading = ref(true)
const sending = ref(false)
const starting = ref(false)
const answers = ref<string[]>(['', '', ''])
let timer: ReturnType<typeof setTimeout> | null = null

const questions = computed(() => ROLE_SWAP_QUESTIONS[props.side])
const isEnt = computed(() => props.side === 'entrepreneur_as_developer')
const mine = computed(() => (isEnt.value ? swap.value?.entrepreneurAnswers : swap.value?.developerAnswers))
const theirs = computed(() => (isEnt.value ? swap.value?.developerAnswers : swap.value?.entrepreneurAnswers))
const filled = computed(() => answers.value.filter((a) => a.trim().length >= 20).length)

async function load() {
  try {
    swap.value = await api<RoleSwap>(`/role-swaps/${props.swapId}`)
    if (isEnt.value && !task.value) {
      task.value = tasks.byId(swap.value.taskId) || (await tasks.fetchOne(swap.value.taskId).catch(() => null))
      names.load([swap.value.developerId])
    }
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
  if (swap.value?.status === 'pending' && mine.value) timer = setTimeout(load, 5000)
}

onMounted(load)
onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
})

async function submit() {
  if (filled.value < 2) {
    toast.error('Ответьте развёрнуто хотя бы на два вопроса (от 20 символов)')
    return
  }
  sending.value = true
  try {
    swap.value = await api<RoleSwap>(`/role-swaps/${props.swapId}/submit`, {
      method: 'POST',
      body: { asRole: props.side, answers: answers.value.map((a) => a.trim()) },
    })
    if (swap.value.status === 'passed') toast.ok('Рокировка пройдена!')
    else if (swap.value.status === 'failed') toast.error('Рокировка не пройдена — подробности в уведомлениях')
    else {
      toast.ok('Ответы отправлены. Ждём вторую сторону.')
      timer = setTimeout(load, 5000)
    }
  } catch (e) {
    toast.error(e)
  } finally {
    sending.value = false
  }
}

async function startPilot() {
  if (!swap.value) return
  starting.value = true
  try {
    await pilots.create({
      taskId: swap.value.taskId,
      developerId: swap.value.developerId,
      roleSwapId: swap.value.id,
      kpi: task.value?.kpi || undefined,
    })
    toast.ok('Пилот запущен')
    navigateTo('/entrepreneur/pilots')
  } catch (e) {
    toast.error(e)
  } finally {
    starting.value = false
  }
}

async function retry() {
  if (!swap.value) return
  try {
    const next = await tasks.startRoleSwap(swap.value.taskId, swap.value.developerId)
    navigateTo(`/entrepreneur/swaps/${next.id}`)
  } catch (e) {
    toast.error(e)
  }
}
</script>

<template>
  <div class="page">
    <div class="grid-side">
      <UiHero
        eyebrow="Рокировка перед пилотом"
        icon="swap"
        :title="'Поменяйтесь\nместами.'"
        :sub="isEnt ? 'Ответьте как исполнитель: так видно, что KPI проверяем и задача понятна обеим сторонам.' : 'Ответьте как владелец бизнеса: так видно, что вы понимаете цену боли и критерий успеха.'"
      />
      <section class="card tile" :class="swap?.status === 'passed' ? 'card--blue' : swap?.status === 'failed' ? 'card--dark' : 'card--dark'">
        <p class="eyebrow">Статус</p>
        <span class="big-num" style="font-size: 42px">
          {{ swap?.status === 'passed' ? 'Пройдена' : swap?.status === 'failed' ? 'Не пройдена' : 'Идёт' }}
        </span>
        <div class="stack" style="gap: 6px">
          <p class="small" style="margin: 0"><UiIcon :name="mine ? 'check' : 'clock'" :size="14" style="display: inline" /> Вы {{ mine ? 'ответили' : 'ещё не ответили' }}</p>
          <p class="small" style="margin: 0">
            <UiIcon :name="theirs ? 'check' : 'clock'" :size="14" style="display: inline" />
            {{ isEnt ? names.name(swap?.developerId || '') : 'Заказчик' }} {{ theirs ? 'ответил(а)' : '— ждём ответа' }}
          </p>
        </div>
      </section>
    </div>

    <UiSkeleton v-if="loading" :rows="3" :height="120" />

    <template v-else-if="swap">
      <section v-if="isEnt && task" class="card card--grey">
        <p class="eyebrow eyebrow--accent">Задача</p>
        <h3 class="h3">{{ task.title }}</h3>
        <p class="small muted" style="margin: 0">KPI: {{ task.kpi || 'не задан' }}</p>
      </section>

      <section v-if="!mine && swap.status === 'pending'" class="stack">
        <div v-for="(q, i) in questions" :key="i" v-reveal="i" class="card">
          <p class="caps text-accent" style="margin: 0 0 8px">Вопрос {{ String(i + 1).padStart(2, '0') }}</p>
          <h3 class="h3" style="margin-bottom: 14px">{{ q }}</h3>
          <div class="field" style="margin: 0">
            <textarea v-model="answers[i]" maxlength="2000" placeholder="Развёрнутый ответ: цифры, данные, критерии…" />
          </div>
          <p class="caps" :class="answers[i].trim().length >= 20 ? 'text-accent' : 'muted'" style="margin: 10px 0 0; font-size: 10px">
            {{ answers[i].trim().length >= 20 ? 'Достаточно' : `${answers[i].trim().length} / 20 символов минимум` }}
          </p>
        </div>
        <button type="button" class="cta-bar" :class="{ 'is-loading': sending }" :disabled="filled < 2" @click="submit">
          <span>Отправить ответы</span>
          <span class="cta-bar__mid">{{ filled }} из 3 готовы</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
      </section>

      <section v-else-if="swap.status === 'pending'" class="card card--ice">
        <p class="eyebrow eyebrow--accent"><span class="dot dot--live" /> Ждём вторую сторону</p>
        <h3 class="h2">Ваши ответы приняты.</h3>
        <p class="muted" style="margin: 0">Вердикт появится, когда ответят оба — страница обновится сама.</p>
      </section>

      <template v-else-if="swap.status === 'passed'">
        <section class="card card--ice">
          <p class="eyebrow eyebrow--accent">✦ AI / Вердикт</p>
          <h3 class="h2">Стороны понимают задачу и критерий успеха.</h3>
        </section>
        <button v-if="isEnt" type="button" class="cta-bar" :class="{ 'is-loading': starting }" @click="startPilot">
          <span>Запустить пилот</span>
          <span class="cta-bar__mid">KPI: {{ task?.kpi || 'из ТЗ' }}</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
        <NuxtLink v-else to="/developer/pilots" class="cta-bar">
          <span>Ждём запуска пилота</span>
          <span class="cta-bar__mid">Заказчик стартует пилот</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </NuxtLink>
      </template>

      <section v-else class="card row row--between">
        <div>
          <p class="eyebrow">AI / Вердикт</p>
          <h3 class="h3">Рокировка не пройдена</h3>
          <p class="small muted" style="margin: 0">Причину AI написал в уведомлениях. Ответы должны касаться этой боли и её KPI.</p>
        </div>
        <button v-if="isEnt" type="button" class="btn btn--dark" @click="retry">Новая попытка</button>
      </section>
    </template>
  </div>
</template>
