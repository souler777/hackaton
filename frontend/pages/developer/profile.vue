<script setup lang="ts">
import type { DeveloperWork, Proof } from '~/types/models'

definePageMeta({ layout: 'developer' })
useHead({ title: 'Профиль — Ключ' })

const dev = useDeveloperStore()
const auth = useAuthStore()
const toast = useToast()

const loading = ref(true)
const works = ref<DeveloperWork[]>([])
const editing = ref(false)
const saving = ref(false)
const adding = ref(false)
const showAdd = ref(false)
const removing = ref('')
const form = reactive({ name: '', company: '' })
const proof = reactive<{ kind: Proof['kind']; title: string; url: string; did: string; effect: string }>({
  kind: 'project',
  title: '',
  url: '',
  did: '',
  effect: '',
})

const KIND_ICON: Record<string, string> = { project: 'bolt', certificate: 'shield', repo: 'github' }
const KIND_HINT: Record<string, { title: string; did: string; effect: string }> = {
  project: { title: 'Бот для приёма заявок в «Ромашке»', did: 'Что сделали: собрал бота на Python, подключил к CRM', effect: 'Заявки обрабатываются за 2 минуты вместо 2 часов' },
  certificate: { title: 'Yandex Practicum: инженер данных', did: 'Чему научились', effect: 'Год выдачи, номер сертификата' },
  repo: { title: 'github.com/you/project', did: 'Что делает проект', effect: 'Звёзды, пользователи, нагрузка' },
}

onMounted(async () => {
  try {
    await Promise.all([dev.fetchMe(), dev.fetchProofs(), dev.fetchReviews()])
    works.value = await api<DeveloperWork[]>('/developers/me/works').catch(() => [])
    form.name = dev.me?.name || ''
    form.company = dev.me?.company || auth.user?.companyName || ''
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
    await auth.saveProfile({ displayName: form.name.trim(), companyName: form.company.trim() || null }).catch(() => undefined)
    editing.value = false
    toast.ok('Профиль сохранён')
  } catch (e) {
    toast.error(e)
  } finally {
    saving.value = false
  }
}

/** «Что сделали» and «Результат» are kept as two lines of the proof note */
function noteOf(did: string, effect: string) {
  return [did.trim() && `Что сделали: ${did.trim()}`, effect.trim() && `Результат: ${effect.trim()}`].filter(Boolean).join('\n')
}

function parseNote(note?: string | null) {
  const text = note || ''
  const did = text.match(/Что сделали:\s*(.+)/)?.[1] || ''
  const effect = text.match(/Результат:\s*(.+)/)?.[1] || ''
  return did || effect ? { did, effect } : { did: text, effect: '' }
}

async function addProof() {
  if (!proof.title.trim()) return
  adding.value = true
  try {
    await dev.addProof({
      kind: proof.kind,
      title: proof.title.trim(),
      url: proof.url.trim() || undefined,
      note: noteOf(proof.did, proof.effect) || undefined,
    })
    Object.assign(proof, { title: '', url: '', did: '', effect: '' })
    showAdd.value = false
    await dev.recompute().catch(() => undefined)
    toast.ok('Добавлено. Навыки пересчитаны.')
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
    await dev.recompute().catch(() => undefined)
  } catch (e) {
    toast.error(e)
  } finally {
    removing.value = ''
  }
}

function host(url: string) {
  try {
    return new URL(url).host.replace(/^www\./, '') + new URL(url).pathname.replace(/\/$/, '')
  } catch {
    return url
  }
}

function safeUrl(url?: string | null) {
  return url && /^https?:\/\//i.test(url) ? url : null
}

/** a code review linked to this proof (by id or by the same repository) */
function reviewOf(p: Proof) {
  return dev.reviews.find((r) => r.status === 'done' && (r.proofId === p.id || (p.url && r.repoUrl && r.repoUrl.toLowerCase().startsWith(p.url.toLowerCase().replace(/\/$/, '')))))
}

const doneReviews = computed(() => dev.reviews.filter((r) => r.status === 'done'))
const bestReview = computed(() => [...doneReviews.value].sort((a, b) => (b.overallScore ?? 0) - (a.overallScore ?? 0))[0])

async function onReviewDone() {
  await dev.fetchMe().catch(() => undefined)
}
</script>

<template>
  <div class="page">
    <div class="pf">
      <div class="card card--dark pf__ava"><span>{{ initialsOf(dev.me?.name || auth.displayName) }}</span></div>
      <section class="card card--hero">
        <div class="card__top">
          <p class="eyebrow">{{ dev.proofs.length || doneReviews.length ? 'Профиль подтверждён' : 'Профиль исполнителя' }}</p>
          <div class="row" style="gap: 6px">
            <NuxtLink v-if="dev.me" :to="`/developers/${dev.me.id}`" class="btn btn--grey btn--sm">Как видят заказчики</NuxtLink>
            <button type="button" class="btn btn--grey btn--sm" @click="editing = !editing">{{ editing ? 'Отмена' : 'Изменить' }}</button>
          </div>
        </div>
        <Transition name="fade" mode="out-in">
          <form v-if="editing" key="edit" class="grid-2" @submit.prevent="saveMe">
            <div class="field"><label>Имя</label><input v-model="form.name" required maxlength="200" /></div>
            <div class="field"><label>Компания</label><input v-model="form.company" maxlength="200" placeholder="ООО «Студия»" /></div>
            <button type="submit" class="btn" :class="{ 'is-loading': saving }" style="justify-self: start">Сохранить</button>
          </form>
          <div v-else key="view">
            <h1 class="display display--md">{{ dev.me?.name || auth.displayName }}</h1>
            <p class="lead">{{ dev.me?.company || auth.user?.companyName || 'Компания не указана' }} · {{ auth.email }}</p>
          </div>
        </Transition>
      </section>
      <UiStatTile :value="dev.avgScore" label="Общий индекс навыков" tone="blue" />
    </div>

    <UiSkeleton v-if="loading" :rows="2" :height="160" />
    <template v-else>
      <DomainWorksList :works="works" own />

      <!-- proofs as large plates -->
      <section class="card">
        <div class="row row--between" style="margin-bottom: 16px">
          <div>
            <p class="eyebrow eyebrow--accent" style="margin: 0 0 6px">Доказательства опыта · {{ dev.proofs.length }}</p>
            <h2 class="h2" style="margin: 0">Проекты, сертификаты, репозитории</h2>
          </div>
          <button type="button" class="btn btn--sm" :class="{ 'btn--grey': showAdd }" @click="showAdd = !showAdd">
            <UiIcon :name="showAdd ? 'close' : 'plus'" :size="14" /> {{ showAdd ? 'Отмена' : 'Добавить' }}
          </button>
        </div>

        <Transition name="fade">
          <form v-if="showAdd" class="pf__add" @submit.prevent="addProof">
            <div class="tabs">
              <button
                v-for="(label, k) in PROOF_KIND"
                :key="k"
                type="button"
                :class="{ 'is-active': proof.kind === k }"
                @click="proof.kind = k as Proof['kind']"
              >
                {{ label }}
              </button>
            </div>
            <div class="grid-2" style="gap: 10px">
              <div class="field" style="margin: 0">
                <label>Название</label>
                <input v-model="proof.title" :placeholder="KIND_HINT[proof.kind].title" required maxlength="300" />
              </div>
              <div class="field" style="margin: 0">
                <label>Ссылка <span class="muted">— если есть</span></label>
                <input v-model="proof.url" type="url" placeholder="https://" />
              </div>
              <div class="field" style="margin: 0">
                <label>{{ proof.kind === 'certificate' ? 'Чему научились' : 'Что сделали' }}</label>
                <textarea v-model="proof.did" rows="2" :placeholder="KIND_HINT[proof.kind].did" maxlength="1500" />
              </div>
              <div class="field" style="margin: 0">
                <label>{{ proof.kind === 'certificate' ? 'Детали' : 'Результат для бизнеса' }}</label>
                <textarea v-model="proof.effect" rows="2" :placeholder="KIND_HINT[proof.kind].effect" maxlength="1500" />
              </div>
            </div>
            <div class="row row--end">
              <button type="submit" class="btn btn--dark btn--sm" :class="{ 'is-loading': adding }" :disabled="!proof.title.trim()">Сохранить</button>
            </div>
          </form>
        </Transition>

        <TransitionGroup v-if="dev.proofs.length" name="list" tag="div" class="plates">
          <article v-for="p in dev.proofs" :key="p.id" class="plate">
            <div class="plate__top">
              <span class="plate__kind"><UiIcon :name="KIND_ICON[p.kind] || 'doc'" :size="15" /> {{ PROOF_KIND[p.kind] }}</span>
              <span v-if="reviewOf(p)" class="pill pill--accent" title="Оценка AI-проверки кода">{{ reviewOf(p)!.overallScore }} / 100</span>
            </div>
            <h3 class="plate__title">{{ p.title }}</h3>
            <dl class="plate__facts">
              <template v-if="parseNote(p.note).did">
                <dt>{{ p.kind === 'certificate' ? 'Чему научились' : 'Что сделали' }}</dt>
                <dd>{{ parseNote(p.note).did }}</dd>
              </template>
              <template v-if="parseNote(p.note).effect">
                <dt>{{ p.kind === 'certificate' ? 'Детали' : 'Результат' }}</dt>
                <dd>{{ parseNote(p.note).effect }}</dd>
              </template>
            </dl>
            <p v-if="!p.note" class="small muted" style="margin: 0">Добавьте, что сделали и какой результат, — так навык засчитывается точнее.</p>
            <div class="plate__foot">
              <a v-if="safeUrl(p.url)" :href="safeUrl(p.url)!" target="_blank" rel="noopener noreferrer" class="plate__link">
                <UiIcon name="arrow-up-right" :size="14" /> {{ host(p.url!) }}
              </a>
              <span v-else />
              <button type="button" class="plate__rm" :class="{ 'is-loading': removing === p.id }" @click="removeProof(p.id)">Убрать</button>
            </div>
          </article>
        </TransitionGroup>
        <UiEmpty
          v-else-if="!showAdd"
          title="Пока пусто"
          text="Добавьте проекты и сертификаты — без них AI не подтвердит навыки и заказчики не увидят ваш опыт."
          icon="doc"
        />
      </section>

      <div class="grid-2" style="align-items: start">
        <section class="card">
          <div class="card__top">
            <p class="eyebrow eyebrow--accent">AI-проверка кода</p>
            <UiIcon name="github" />
          </div>
          <h2 class="h3">Отправить проект на проверку</h2>
          <p class="small muted" style="margin: 0 0 14px">Можно несколько подряд — проверяются в фоне, по одному.</p>
          <DomainProjectUpload />
        </section>

        <div class="stack">
          <section v-if="bestReview" class="card card--dark">
            <p class="eyebrow">Лучшая оценка кода</p>
            <span class="big-num"><UiCountUp :value="bestReview.overallScore ?? 0" /></span>
            <p class="caps" style="margin: 6px 0 0">{{ LEVEL[bestReview.level || ''] || '' }} · {{ bestReview.name }}</p>
            <p v-if="bestReview.report?.summary?.businessSummary" class="small" style="color: #d7d7da; margin: 12px 0 0">
              {{ bestReview.report.summary.businessSummary }}
            </p>
            <NuxtLink :to="`/reviews/${bestReview.id}`" class="btn btn--light btn--sm" style="margin-top: 14px">Подробный отчёт →</NuxtLink>
          </section>
          <section class="card">
            <p class="eyebrow">История проверок</p>
            <DomainReviewQueue compact @finished="onReviewDone" />
          </section>
        </div>
      </div>
    </template>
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
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
  padding: 16px;
  border-radius: 18px;
  background: var(--surface-2);
}

.pf__add .field input,
.pf__add .field textarea {
  background: #fff;
}

.plates {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.plate {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 210px;
  padding: 20px;
  border: 1px solid var(--line);
  border-radius: 20px;
  background: var(--surface);
  transition:
    border-color 0.25s,
    transform 0.3s var(--ease),
    box-shadow 0.3s var(--ease);
}

.plate:hover {
  border-color: var(--frame);
  transform: translateY(-2px);
  box-shadow: var(--shadow);
}

.plate__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.plate__kind {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent-ink);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.plate__title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 19px;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.04em;
  overflow-wrap: anywhere;
}

.plate__facts {
  display: grid;
  gap: 2px;
  margin: 0;
}

.plate__facts dt {
  color: var(--muted);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.plate__facts dd {
  margin: 0 0 8px;
  font-size: 14px;
  line-height: 1.4;
}

.plate__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.plate__link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
  color: var(--accent);
  font-size: 13px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.plate__rm {
  flex: none;
  padding: 6px 12px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: var(--muted);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.plate__rm:hover {
  background: var(--danger-soft);
  color: var(--danger);
}

@media (max-width: 900px) {
  .pf {
    grid-template-columns: minmax(0, 1fr);
  }
  .pf__ava {
    display: none;
  }
}
</style>
