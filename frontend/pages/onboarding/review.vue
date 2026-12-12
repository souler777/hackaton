<script setup lang="ts">
import type { CodeReview } from '~/types/models'

definePageMeta({ layout: 'auth' })
useHead({ title: 'Проверяем компетенции — Ключ' })

const route = useRoute()
const dev = useDeveloperStore()
const review = ref<CodeReview | null>(null)
const error = ref('')
let timer: ReturnType<typeof setTimeout> | null = null

const id = computed(() => String(route.query.id || ''))
const finished = computed(() => review.value?.status === 'done' || review.value?.status === 'failed')

async function poll() {
  if (!id.value) return
  try {
    review.value = await dev.fetchReview(id.value)
    error.value = ''
  } catch (e) {
    error.value = errorText(e)
  }
  if (!finished.value) timer = setTimeout(poll, 2000)
}

onMounted(poll)
onBeforeUnmount(() => {
  if (timer) clearTimeout(timer)
})
</script>

<template>
  <div class="rv">
    <div class="rv__mark" :class="{ 'is-done': review?.status === 'done' }" aria-hidden="true"><span /></div>
    <div>
      <div class="row row--between">
        <p class="eyebrow">AI / Анализ · {{ review?.name || 'проект' }}</p>
        <span class="text-accent"><UiIcon name="doc" /></span>
      </div>
      <h1 class="display display--md title-in"><span><span>Проверяем</span></span><span><span>компетенции</span></span></h1>

      <div style="margin-top: 26px">
        <UiEmpty v-if="!id" title="Проверка не запущена" text="Вернитесь и загрузите проект." icon="upload" />
        <UiSkeleton v-else-if="!review && !error" :rows="3" :height="74" />
        <DomainReviewProgress v-else :review="review" />
      </div>

      <p v-if="error" class="form-error" style="margin-top: 14px">{{ error }}</p>
      <p v-if="review?.status === 'failed'" class="form-error" style="margin-top: 14px">
        {{ review.error || 'Проверка не удалась.' }}
      </p>
      <Transition name="fade">
        <div v-if="review?.status === 'done'" class="rv__score">
          <span class="big-num text-accent"><UiCountUp :value="review.overallScore ?? 0" /></span>
          <div>
            <p class="caps" style="margin: 0">Оценка проекта · {{ LEVEL[review.level || ''] || '—' }}</p>
            <p class="small muted" style="margin: 4px 0 0">Отчёт сохранён в профиле и учтён в компетенциях.</p>
          </div>
        </div>
      </Transition>

      <div class="row row--end" style="margin-top: 24px">
        <NuxtLink to="/onboarding/skills" class="btn btn--grey">← Назад</NuxtLink>
        <NuxtLink to="/onboarding/done" class="btn" :class="{ 'btn--dark': !finished }">
          {{ finished ? 'Продолжить' : 'Продолжить в фоне' }} <UiIcon name="arrow" :size="16" class="arrow" />
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<style scoped>
.rv {
  display: grid;
  grid-template-columns: 170px minmax(0, 1fr);
  gap: 32px;
}

.rv__mark {
  display: grid;
  place-items: center;
  width: 170px;
  height: 170px;
  border-radius: 28px;
  background: var(--dark);
}

.rv__mark span {
  width: 64px;
  height: 64px;
  border: 7px solid #fff;
  border-radius: 10px;
  transform: rotate(45deg);
  animation: spin-diamond 2.6s var(--ease) infinite;
}

.rv__mark.is-done {
  background: var(--accent);
}

.rv__mark.is-done span {
  animation: none;
}

.rv__score {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-top: 18px;
  padding: 18px 22px;
  border-radius: 18px;
  background: var(--accent-soft);
}

@media (max-width: 760px) {
  .rv {
    grid-template-columns: 1fr;
  }
  .rv__mark {
    width: 96px;
    height: 96px;
  }
  .rv__mark span {
    width: 36px;
    height: 36px;
    border-width: 5px;
  }
}
</style>
