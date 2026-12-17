<script setup lang="ts">
import type { DemoReviewResponse } from '~/types/models'

definePageMeta({ layout: 'developer' })

const route = useRoute()
const dev = useDeveloperStore()
const keys = useKeysStore()
const pilots = usePilotsStore()
const chats = useChatsStore()
const toast = useToast()
const writing = ref(false)

const loading = ref(!dev.ordersLoaded)
const pitch = ref('')
const checking = ref(false)
const result = ref<DemoReviewResponse | null>(null)
const questions = ref<string[]>([])
const asking = ref(false)

async function ask() {
  if (!order.value) return
  asking.value = true
  try {
    questions.value = (await api<{ questions: string[] }>('/ai/chat/clarifying-questions', { method: 'POST', body: { taskId: order.value.taskId } })).questions
  } catch (e) {
    toast.error(e)
  } finally {
    asking.value = false
  }
}

const order = computed(() => dev.orders.find((o) => o.id === String(route.params.id)))
useHead({ title: () => `${order.value?.title || 'Заказ'} — Ключ` })

onMounted(async () => {
  try {
    if (!dev.ordersLoaded) await dev.fetchOrders()
    if (order.value?.access === 'exclusive-you') {
      // opening an exclusive order keeps the key alive (AFK rule on the server)
      await keys.fetchMine()
      const k = keys.myActive.find((x) => x.industry === order.value?.industry) || keys.myActive[0]
      if (k) keys.touch(k.id).catch(() => undefined)
    }
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

const keyState = computed(() => {
  const a = order.value?.access
  if (a === 'exclusive-you') return { label: 'Ваш', note: 'Похожие задачи видите только вы — у вас ключ' }
  if (a === 'locked-by-other') return { label: 'Занят', note: 'Ключ на такие задачи у другого исполнителя' }
  return { label: 'Свободен', note: 'Задача открыта для всех' }
})

const chat = computed(() => chats.items.find((c) => c.taskId === order.value?.taskId))
const budget = computed(() => (order.value?.budgetRub ? `${order.value.budgetRub.toLocaleString('ru-RU')} ₽` : order.value?.budget))

async function write() {
  if (!order.value) return
  writing.value = true
  try {
    const c = chat.value || (await chats.open({ taskId: order.value.taskId }))
    navigateTo({ path: '/developer/chats', query: { id: c.id } })
  } catch (e) {
    toast.error(e)
  } finally {
    writing.value = false
  }
}

async function check() {
  if (!order.value) return
  if (pitch.value.trim().length < 30) {
    toast.error('Опишите подход подробнее: что сделаете, на каких данных, какой результат')
    return
  }
  checking.value = true
  try {
    result.value = await pilots.demoPreflight(order.value.taskId, pitch.value)
  } catch (e) {
    toast.error(e)
  } finally {
    checking.value = false
  }
}
</script>

<template>
  <div class="page">
    <UiSkeleton v-if="loading" :rows="3" :height="180" />
    <UiEmpty v-else-if="!order" title="Заказ не найден" text="Возможно, задача закрыта или ушла под чужой ключ." icon="search">
      <NuxtLink to="/developer/orders" class="btn btn--dark">К заказам</NuxtLink>
    </UiEmpty>

    <template v-else>
      <div class="grid-side grid-side--narrow">
        <section class="card card--hero">
          <p class="eyebrow">{{ order.industry || 'Отрасль не указана' }} · заказ {{ order.id.slice(-6).toUpperCase() }}</p>
          <h1 class="display display--md title-in"><span><span>{{ order.title }}</span></span></h1>
          <div class="row" style="margin-top: 16px">
            <span class="caps text-accent">{{ keyState.note }}</span>
            <span v-if="order.publishedForced" class="pill pill--warn" title="Заказчик опубликовал задачу, хотя AI нашёл пробелы — уточните детали в чате">
              Без одобрения AI
            </span>
          </div>
          <button v-if="order.access !== 'locked-by-other'" type="button" class="btn" style="margin-top: 18px" :class="{ 'is-loading': writing }" @click="write">
            <UiIcon name="chat" :size="16" /> {{ chat ? 'Открыть переписку' : 'Написать заказчику' }}
          </button>
        </section>
        <section class="card tile" :class="order.access === 'locked-by-other' ? 'card--dark' : 'card--blue'">
          <div v-if="order.access !== 'locked-by-other'" class="od__frame">
            <UiIcon name="key" :size="96" class="od__key" />
          </div>
          <UiIcon v-else name="lock" :size="54" class="od__key" />
          <div>
            <p class="caps" style="margin: 0 0 6px">Ключ на такие задачи</p>
            <span class="big-num" style="font-size: 48px">{{ keyState.label }}</span>
          </div>
        </section>
      </div>

      <div class="od">
        <section v-reveal class="card">
          <div class="card__top">
            <p class="eyebrow eyebrow--accent">Проблема</p>
            <span class="card__icon"><UiIcon name="flag" /></span>
          </div>
          <p class="od__pain">{{ order.pain || 'Заказчик не описал проблему — уточните в чате.' }}</p>
          <dl class="od__spec">
            <template v-if="order.constraints"><dt>Ограничения</dt><dd>{{ order.constraints }}</dd></template>
            <template v-if="order.kpi"><dt>Как примут результат</dt><dd>{{ order.kpi }}</dd></template>
            <template v-if="order.expectedResult"><dt>Срок и формат</dt><dd>{{ order.expectedResult }}</dd></template>
          </dl>
          <div class="row" style="gap: 32px; margin-top: 18px">
            <div>
              <span class="num text-accent od__fig">{{ budget }}</span>
              <p class="caps" style="margin: 0">бюджет</p>
            </div>
            <div>
              <span class="num text-accent od__fig">{{ order.deadline }}</span>
              <p class="caps" style="margin: 0">срок</p>
            </div>
          </div>
        </section>
        <section v-reveal="1" class="card card--dark">
          <div class="card__top">
            <p class="eyebrow">Как получить заказ</p>
            <UiIcon name="check" />
          </div>
          <ol class="bullets" style="color: #d7d7da">
            <li>Напишите заказчику: как решите и что нужно от него</li>
            <li>Договоритесь о сроке и результате в чате</li>
            <li>Заказчик начинает работу с вами</li>
            <li>Результат подтверждён — вы получаете ключ</li>
          </ol>
        </section>
        <section v-reveal="2" class="card card--ice tile">
          <span class="od__diamond" />
          <div>
            <p class="eyebrow eyebrow--accent">Совпадение с вашим опытом</p>
            <span class="big-num text-accent" style="font-size: 54px"><UiCountUp :value="Math.round(order.matchPercent)" />%</span>
            <p style="margin: 8px 0 0">
              {{ order.matchPercent >= 60 ? 'Задача подходит вам по подтверждённому опыту.' : 'Частичное совпадение — добавьте похожие проекты в профиль.' }}
            </p>
          </div>
        </section>
      </div>

      <section v-if="order.access !== 'locked-by-other'" v-reveal class="card card--grey">
        <div class="row row--between">
          <div>
            <p class="eyebrow">AI / Подготовка к разговору</p>
            <h3 class="h3">Что уточнить у заказчика</h3>
          </div>
          <button type="button" class="btn btn--dark btn--sm" :class="{ 'is-loading': asking }" @click="ask">Сгенерировать вопросы</button>
        </div>
        <Transition name="fade">
          <ul v-if="questions.length" class="bullets" style="margin-top: 12px">
            <li v-for="q in questions" :key="q">{{ q }}</li>
          </ul>
        </Transition>
      </section>

      <section v-if="order.access !== 'locked-by-other'" v-reveal class="card">
        <p class="eyebrow">Проверьте свой подход с AI</p>
        <h3 class="h2">Закроет ли ваше решение задачу заказчика?</h3>
        <div class="field">
          <textarea v-model="pitch" placeholder="Как решите: подход, данные, ожидаемые цифры…" />
        </div>
        <Transition name="fade">
          <div v-if="result" class="grid-side" style="margin-bottom: 14px">
            <div class="inset">
              <p style="margin: 0 0 8px; font-weight: 700">{{ result.summary }}</p>
              <ul v-if="result.strengths.length" class="ticks small">
                <li v-for="s in result.strengths" :key="s">{{ s }}</li>
              </ul>
              <ul v-if="result.gaps.length" class="bullets small" style="margin-top: 8px">
                <li v-for="g in result.gaps" :key="g">{{ g }}</li>
              </ul>
            </div>
            <div class="card card--blue tile" style="padding: 18px">
              <span class="big-num" style="font-size: 52px"><UiCountUp :value="Math.round(result.coveragePercent)" />%</span>
              <span class="caps">покрытие задачи</span>
            </div>
          </div>
        </Transition>
        <button type="button" class="cta-bar" :class="{ 'is-loading': checking }" @click="check">
          <span>Проверить подход</span>
          <span class="cta-bar__mid">AI сверит с проблемой и результатом</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
      </section>
    </template>
  </div>
</template>

<style scoped>
.od {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(0, 0.8fr) minmax(0, 0.6fr);
  gap: 14px;
}

.od__pain {
  margin: 0;
  font-size: clamp(17px, 1.6vw, 21px);
  line-height: 1.35;
}

.od__fig {
  display: block;
  font-size: clamp(22px, 2.4vw, 32px);
  font-weight: 500;
}

.od__spec {
  display: grid;
  gap: 2px;
  margin: 18px 0 0;
}

.od__spec dt {
  margin-top: 8px;
  color: var(--muted);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.od__spec dd {
  margin: 0;
  line-height: 1.45;
}

.od__frame {
  display: grid;
  place-items: center;
  width: 132px;
  height: 132px;
  border-radius: 22px;
  background: var(--dark);
}

.od__key {
  animation: float 4s ease-in-out infinite;
}

.od__diamond {
  width: 26px;
  height: 26px;
  margin: 4px;
  border: 2.5px solid var(--accent);
  border-radius: 4px;
  transform: rotate(45deg);
}

@media (max-width: 960px) {
  .od {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
