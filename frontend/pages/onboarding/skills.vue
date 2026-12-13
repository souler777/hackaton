<script setup lang="ts">
/** Developer proofs: GitHub repos or ZIP archives go to the AI code review. Several can be sent — they run in the background. */
definePageMeta({ layout: 'auth' })
useHead({ title: 'Проекты для проверки — Ключ' })

const dev = useDeveloperStore()
const auth = useAuthStore()

onMounted(() => {
  if (auth.role !== 'developer') return navigateTo(auth.homePath, { replace: true })
  dev.fetchReviews().catch(() => undefined)
})

const sent = computed(() => dev.reviews.length)
</script>

<template>
  <div>
    <p class="eyebrow">Подтверждение опыта</p>
    <h1 class="display display--md title-in"><span><span>Покажите, что</span></span><span><span>вы умеете</span></span></h1>
    <p class="lead">
      Добавьте один или несколько проектов — AI проверит код и составит профиль навыков. Оценки ставит сервер по фактам.
      Проверка идёт в фоне, ждать не нужно.
    </p>

    <div class="sk">
      <section>
        <DomainProjectUpload />
      </section>
      <section class="sk__queue">
        <p class="eyebrow" style="margin: 0 0 10px">Отправлено на проверку · {{ sent }}</p>
        <DomainReviewQueue />
      </section>
    </div>

    <div class="row row--between" style="margin-top: 24px">
      <NuxtLink to="/onboarding/gosuslugi" class="btn btn--grey">← Назад</NuxtLink>
      <NuxtLink to="/onboarding/done" class="btn" :class="{ 'btn--dark': !sent }">
        {{ sent ? 'Продолжить' : 'Пропустить пока' }} <UiIcon name="arrow" :size="16" class="arrow" />
      </NuxtLink>
    </div>
  </div>
</template>

<style scoped>
.sk {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  gap: 24px;
  margin-top: 28px;
  align-items: start;
}

.sk__queue {
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: var(--r);
}

@media (max-width: 860px) {
  .sk {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
