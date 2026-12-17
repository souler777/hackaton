<script setup lang="ts">
import type { CodeReview, DeveloperProfile, DeveloperWork, Key } from '~/types/models'

/** Public developer profile (Figma «Максим Ветров»): open to anyone, CTA for the entrepreneur from a task. */
const route = useRoute()
const auth = useAuthStore()
const dev = useDeveloperStore()
const chats = useChatsStore()
const toast = useToast()

setPageLayout(auth.role === 'entrepreneur' && auth.onboardingDone ? 'entrepreneur' : auth.role === 'developer' && auth.onboardingDone ? 'developer' : 'default')

const id = computed(() => String(route.params.id))
const taskId = computed(() => (typeof route.query.taskId === 'string' ? route.query.taskId : ''))
const person = ref<DeveloperProfile | null>(null)
const reviews = ref<CodeReview[]>([])
const works = ref<DeveloperWork[]>([])
const keys = ref<Key[]>([])
const loading = ref(true)
const inviting = ref(false)

useHead({ title: () => `${person.value?.name || 'Разработчик'} — Ключ` })

onMounted(async () => {
  try {
    person.value = await dev.profile(id.value, true)
    reviews.value = await dev.publicReviews(id.value).catch(() => [])
    works.value = await api<DeveloperWork[]>(`/developers/${id.value}/works`, { auth: false }).catch(() => [])
    if (auth.isAuthenticated) keys.value = (await api<Key[]>('/keys').catch(() => [])).filter((k) => k.holderDeveloperId === id.value)
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

const cats = computed(() => [...(person.value?.categories || [])].sort((a, b) => b.score - a.score))
const rating = computed(() => (cats.value.length ? Math.round(cats.value.reduce((a, c) => a + c.score, 0) / cats.value.length) : 0))
const key = computed(() => keys.value[0])
const best = computed(() => reviews.value.filter((r) => r.status === 'done').sort((a, b) => (b.overallScore ?? 0) - (a.overallScore ?? 0))[0])
/** «−43% времени обработки» → big «−43%» + rest; a text effect stays text */
const effect = computed(() => {
  const text = key.value?.confirmedEffect || ''
  const m = text.match(/^\s*([−+-]?\d+(?:[.,]\d+)?\s*%?)\s*(.*)$/)
  return m ? { figure: m[1].replace(/\s+/g, ''), rest: m[2] } : { figure: '', rest: text }
})
const canInvite = computed(() => auth.role === 'entrepreneur' && !!taskId.value)

async function invite() {
  inviting.value = true
  try {
    const chat = await chats.open({ taskId: taskId.value, developerId: id.value })
    navigateTo({ path: '/entrepreneur/chats', query: { id: chat.id } })
  } catch (e) {
    toast.error(e)
  } finally {
    inviting.value = false
  }
}
</script>

<template>
  <div :class="{ container: !auth.isAuthenticated }">
    <header v-if="!auth.isAuthenticated" class="row row--between" style="padding: 20px 0">
      <UiLogo />
      <NuxtLink to="/auth/register" class="btn btn--sm">Регистрация</NuxtLink>
    </header>

    <div class="page">
      <UiSkeleton v-if="loading" :rows="3" :height="180" />
      <UiEmpty v-else-if="!person" title="Профиль не найден" icon="user" />

      <template v-else>
        <div class="pp">
          <div class="card card--dark pp__ava"><span>{{ initialsOf(person.name) }}</span></div>
          <section class="card card--hero">
            <div class="card__top">
              <p class="eyebrow">{{ person.proofIds.length ? 'Профиль подтверждён' : 'Профиль разработчика' }}</p>
              <span class="card__icon"><UiIcon name="shield" :size="22" /></span>
            </div>
            <h1 class="display display--md title-in">
              <span v-for="(part, i) in person.name.split(' ').slice(0, 2)" :key="i"><span>{{ part }}</span></span>
            </h1>
            <p class="lead">
              {{ person.company || 'Самостоятельно' }} · {{ person.proofIds.length }}
              {{ plural(person.proofIds.length, ['доказательство', 'доказательства', 'доказательств']) }}
            </p>
          </section>
          <UiStatTile :value="rating" label="Рейтинг платформы" tone="blue" />
        </div>

        <div class="grid-3">
          <section v-reveal class="card">
            <div class="card__top">
              <p class="eyebrow eyebrow--accent">Экспертиза / {{ String(cats.length).padStart(2, '0') }}</p>
              <span class="card__icon"><UiIcon name="check" /></span>
            </div>
            <div v-for="c in cats.slice(0, 3)" :key="c.id" style="margin-bottom: 16px">
              <h3 class="h3">{{ c.name }}</h3>
              <div class="bar" style="margin: 8px 0"><span :style="{ width: `${c.score}%` }" /></div>
              <p class="caps" style="margin: 0; font-size: 10px">{{ VERDICT[c.verdict] }} · {{ Math.round(c.score) }}/100</p>
            </div>
            <p v-if="!cats.length" class="muted">Компетенции появятся после проверки доказательств.</p>
          </section>

          <section v-reveal="1" class="card card--blue tile pp__keycard">
            <p class="eyebrow">{{ key ? 'Активный ключ' : 'Ключ' }}</p>
            <div class="pp__stage">
              <div class="pp__key">
                <UiIcon name="key" :size="132" />
                <span class="caps">{{ key ? `K—${key.id.slice(-4).toUpperCase()}` : 'Свободен' }}</span>
              </div>
              <div v-if="key" class="pp__foot">
                <p class="caps">Осталось</p>
                <UiCountdown :to="key.expiresAt" compact />
              </div>
              <p v-else class="pp__free">Активных ключей нет — ключ свободен.</p>
            </div>
          </section>

          <section v-reveal="2" class="card card--dark tile">
            <div class="card__top">
              <p class="eyebrow">{{ key ? 'Подтверждённый эффект' : 'Проверка кода' }}</p>
              <UiIcon name="chart" />
            </div>
            <template v-if="key">
              <span v-if="effect.figure" class="big-num" style="font-size: clamp(40px, 4vw, 64px)">{{ effect.figure }}</span>
              <p style="margin: 0; font-family: var(--font-display); font-size: 19px; line-height: 1.2; letter-spacing: -0.04em">
                {{ effect.rest }}
              </p>
              <p class="caps muted" style="margin: 0">{{ key.industry }}</p>
            </template>
            <template v-else-if="best">
              <span class="big-num"><UiCountUp :value="best.overallScore ?? 0" /></span>
              <p class="caps" style="margin: 0">{{ LEVEL[best.level || ''] }} · {{ best.name }}</p>
              <NuxtLink :to="`/reviews/${best.id}`" class="btn btn--light btn--sm" style="align-self: flex-start">Отчёт →</NuxtLink>
            </template>
            <p v-else class="muted" style="margin: 0">Код ещё не проверялся.</p>
          </section>
        </div>

        <DomainWorksList :works="works" />

        <section v-if="reviews.length" class="card">
          <p class="eyebrow eyebrow--accent">Проверенные проекты · {{ reviews.length }}</p>
          <ul class="list">
            <li v-for="rv in reviews" :key="rv.id" class="row row--between">
              <div style="min-width: 0">
                <strong>{{ rv.name }}</strong>
                <p class="small muted" style="margin: 0">{{ LEVEL[rv.level || ''] || '' }} · {{ shortDate(rv.finishedAt || rv.createdAt) }}</p>
              </div>
              <NuxtLink :to="`/reviews/${rv.id}`" class="pill pill--accent">{{ rv.overallScore }} / 100 · отчёт →</NuxtLink>
            </li>
          </ul>
        </section>

        <button v-if="canInvite" type="button" class="cta-bar" :class="{ 'is-loading': inviting }" @click="invite">
          <span>Написать исполнителю</span>
          <span class="cta-bar__mid">Обсудите задачу в чате</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </button>
        <NuxtLink v-else-if="auth.role === 'entrepreneur'" to="/entrepreneur/developers" class="cta-bar">
          <span>К подборке по задаче</span>
          <span class="cta-bar__mid">Написать можно из подборки</span>
          <UiIcon name="arrow" :size="22" class="cta-bar__arrow" />
        </NuxtLink>
      </template>
    </div>
  </div>
</template>

<style scoped>
.pp {
  display: grid;
  grid-template-columns: 190px minmax(0, 1fr) 200px;
  gap: 14px;
}

.pp__ava {
  border-radius: var(--r-lg);
}

.pp__ava span {
  font-family: var(--font-display);
  font-size: 72px;
  font-weight: 600;
  letter-spacing: -0.06em;
  line-height: 1;
}

.pp__keycard {
  gap: 14px;
}

.pp__stage {
  display: flex;
  flex: 1;
  flex-direction: column;
  justify-content: space-between;
  gap: 18px;
  width: 100%;
  min-height: 280px;
  padding: 16px 16px 18px;
  border-radius: 22px;
  background: var(--dark);
  color: #fff;
}

.pp__key {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.pp__foot .caps,
.pp__free {
  margin: 0 0 6px;
  color: rgba(255, 255, 255, 0.72);
}

.pp__stage :deep(.cd) {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: end;
  column-gap: 12px;
  color: #fff;
}

.pp__stage :deep(.cd__days) {
  grid-column: 1;
  grid-row: 1;
  font-size: 72px;
}

.pp__stage :deep(.cd > .caps) {
  grid-column: 1;
  grid-row: 2;
  color: rgba(255, 255, 255, 0.72);
}

.pp__stage :deep(.cd__clock) {
  grid-column: 2;
  grid-row: 1 / span 2;
  justify-self: end;
  margin: 0;
  color: #fff;
}

.pp__key :deep(.ico-key) {
  align-self: center;
}

.pp__key :deep(img) {
  animation: float 4s ease-in-out infinite;
}

.pp__key .caps {
  color: #fff;
}

@media (max-width: 900px) {
  .pp {
    grid-template-columns: minmax(0, 1fr);
  }
  .pp__ava {
    display: none;
  }
}
</style>
