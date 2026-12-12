<script setup lang="ts">
import type { Proof } from '~/types/models'

definePageMeta({ layout: 'developer' })
useHead({ title: 'Профиль — Ключ' })

const dev = useDeveloperStore()
const auth = useAuthStore()
const toast = useToast()

const loading = ref(true)
const editing = ref(false)
const saving = ref(false)
const adding = ref(false)
const removing = ref('')
const form = reactive({ name: '', company: '' })
const proof = reactive<{ kind: Proof['kind']; title: string; url: string; note: string }>({ kind: 'project', title: '', url: '', note: '' })

onMounted(async () => {
  try {
    await Promise.all([dev.fetchMe(), dev.fetchProofs(), dev.fetchReviews()])
    form.name = dev.me?.name || ''
    form.company = dev.me?.company || ''
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

async function saveMe() {
  saving.value = true
  try {
    await dev.patchMe({ name: form.name.trim(), company: form.company.trim() || null })
    editing.value = false
    toast.ok('Профиль сохранён')
  } catch (e) {
    toast.error(e)
  } finally {
    saving.value = false
  }
}

async function addProof() {
  if (!proof.title.trim()) return
  adding.value = true
  try {
    await dev.addProof({ kind: proof.kind, title: proof.title.trim(), url: proof.url.trim() || undefined, note: proof.note.trim() || undefined })
    Object.assign(proof, { title: '', url: '', note: '' })
    toast.ok('Доказательство добавлено. Пересчитайте компетенции.')
  } catch (e) {
    toast.error(e)
  } finally {
    adding.value = false
  }
}

async function removeProof(id: string) {
  removing.value = id
  try {
    await dev.removeProof(id)
  } catch (e) {
    toast.error(e)
  } finally {
    removing.value = ''
  }
}

const doneReviews = computed(() => dev.reviews.filter((r) => r.status === 'done'))
const bestReview = computed(() => [...doneReviews.value].sort((a, b) => (b.overallScore ?? 0) - (a.overallScore ?? 0))[0])
</script>

<template>
  <div class="page">
    <div class="pf">
      <div class="card card--dark pf__ava"><span>{{ initialsOf(dev.me?.name || auth.displayName) }}</span></div>
      <section class="card card--hero">
        <div class="card__top">
          <p class="eyebrow">{{ dev.proofs.length ? 'Профиль подтверждён' : 'Профиль разработчика' }}</p>
          <div class="row" style="gap: 6px">
            <NuxtLink v-if="dev.me" :to="`/developers/${dev.me.id}`" class="btn btn--grey btn--sm">Публичный вид</NuxtLink>
            <button type="button" class="btn btn--grey btn--sm" @click="editing = !editing">{{ editing ? 'Отмена' : 'Изменить' }}</button>
          </div>
        </div>
        <Transition name="fade" mode="out-in">
          <form v-if="editing" key="edit" class="grid-2" @submit.prevent="saveMe">
            <div class="field"><label>Имя</label><input v-model="form.name" required maxlength="200" /></div>
            <div class="field"><label>Компания</label><input v-model="form.company" maxlength="200" placeholder="Необязательно" /></div>
            <button type="submit" class="btn" :class="{ 'is-loading': saving }" style="justify-self: start">Сохранить</button>
          </form>
          <div v-else key="view">
            <h1 class="display display--md">{{ dev.me?.name || auth.displayName }}</h1>
            <p class="lead">{{ dev.me?.company || 'Самостоятельно' }} · {{ auth.email }}</p>
          </div>
        </Transition>
      </section>
      <UiStatTile :value="dev.avgScore" label="Рейтинг платформы" tone="blue" />
    </div>

    <UiSkeleton v-if="loading" :rows="2" :height="160" />
    <div v-else class="grid-2" style="align-items: start">
      <section class="card">
        <div class="card__top">
          <p class="eyebrow eyebrow--accent">Доказательства / {{ dev.proofs.length }}</p>
          <span class="card__icon"><UiIcon name="doc" /></span>
        </div>
        <h2 class="h2">Проекты, сертификаты, репозитории</h2>
        <TransitionGroup name="list" tag="ul" class="list">
          <li v-for="p in dev.proofs" :key="p.id" class="row row--between" style="flex-wrap: nowrap">
            <div style="min-width: 0">
              <p class="caps text-accent" style="margin: 0; font-size: 10px">{{ PROOF_KIND[p.kind] }}</p>
              <strong>{{ p.title }}</strong>
              <p v-if="p.note" class="small muted" style="margin: 2px 0 0">{{ p.note }}</p>
              <a v-if="p.url" :href="p.url" target="_blank" rel="noopener noreferrer" class="link small">{{ p.url }}</a>
            </div>
            <button type="button" class="btn btn--grey btn--sm" :class="{ 'is-loading': removing === p.id }" @click="removeProof(p.id)">Убрать</button>
          </li>
        </TransitionGroup>
        <p v-if="!dev.proofs.length" class="muted">Доказательств пока нет — без них AI не подтвердит компетенции.</p>

        <form class="pf__add" @submit.prevent="addProof">
          <p class="label" style="margin: 0 0 10px">Добавить</p>
          <div class="tabs" style="margin-bottom: 10px">
            <button v-for="(label, k) in PROOF_KIND" :key="k" type="button" :class="{ 'is-active': proof.kind === k }" @click="proof.kind = k as Proof['kind']">{{ label }}</button>
          </div>
          <div class="field" style="margin-bottom: 8px"><input v-model="proof.title" placeholder="Название" required maxlength="300" /></div>
          <div class="grid-2" style="gap: 8px">
            <div class="field" style="margin: 0"><input v-model="proof.url" type="url" placeholder="Ссылка (необязательно)" /></div>
            <div class="field" style="margin: 0"><input v-model="proof.note" placeholder="Что сделали, эффект" maxlength="1000" /></div>
          </div>
          <button type="submit" class="btn btn--dark btn--sm" style="margin-top: 12px" :class="{ 'is-loading': adding }">Добавить</button>
        </form>
      </section>

      <div class="stack">
        <section class="card card--dark">
          <div class="card__top">
            <p class="eyebrow">AI-проверка кода</p>
            <UiIcon name="github" />
          </div>
          <template v-if="bestReview">
            <span class="big-num"><UiCountUp :value="bestReview.overallScore ?? 0" /></span>
            <p class="caps" style="margin: 6px 0 0">{{ LEVEL[bestReview.level || ''] || '' }} · {{ bestReview.name }}</p>
            <p v-if="bestReview.report?.summary?.businessSummary" class="small" style="color: #d7d7da; margin: 12px 0 0">
              {{ bestReview.report.summary.businessSummary }}
            </p>
          </template>
          <p v-else class="muted" style="margin: 0">Проверенный код — самое сильное доказательство. Оценку ставит сервер по фактам.</p>
          <NuxtLink to="/onboarding/skills" class="btn btn--light btn--sm" style="margin-top: 18px">Проверить проект →</NuxtLink>
        </section>

        <section v-if="dev.reviews.length" class="card">
          <p class="eyebrow">История проверок</p>
          <ul class="list">
            <li v-for="r in dev.reviews" :key="r.id" class="row row--between">
              <div>
                <strong>{{ r.name }}</strong>
                <p class="small muted" style="margin: 0">{{ shortDate(r.createdAt) }} · {{ r.source === 'github' ? 'GitHub' : 'архив' }}</p>
              </div>
              <span v-if="r.status === 'done'" class="pill pill--accent">{{ r.overallScore }} / 100</span>
              <span v-else-if="r.status === 'failed'" class="pill pill--danger" :title="r.error || ''">Ошибка</span>
              <NuxtLink v-else :to="`/onboarding/review?id=${r.id}`" class="pill pill--solid"><span class="dot dot--live" /> {{ r.progress }}%</NuxtLink>
            </li>
          </ul>
        </section>
      </div>
    </div>
  </div>
</template>

<style scoped>
.pf {
  display: grid;
  grid-template-columns: 190px minmax(0, 1fr) 200px;
  gap: 14px;
}

.pf__ava {
  border-radius: var(--r-lg);
}

.pf__ava span {
  font-family: var(--font-display);
  font-size: 72px;
  font-weight: 600;
  letter-spacing: -0.06em;
  line-height: 1;
}

.pf__add {
  margin-top: 18px;
  padding: 16px;
  border-radius: 16px;
  background: var(--surface-2);
}

.pf__add .field input {
  background: #fff;
}

@media (max-width: 900px) {
  .pf {
    grid-template-columns: 1fr;
  }
  .pf__ava {
    display: none;
  }
}
</style>
