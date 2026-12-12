<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'Компетенции — Ключ' })

const dev = useDeveloperStore()
const toast = useToast()
const loading = ref(!dev.me)
const recomputing = ref(false)

onMounted(async () => {
  try {
    await dev.fetchCategories()
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

const sorted = computed(() => [...dev.categories].sort((a, b) => b.score - a.score))
const weakest = computed(() => sorted.value[sorted.value.length - 1])

async function recompute() {
  recomputing.value = true
  try {
    await dev.recompute()
    toast.ok('AI пересчитал компетенции по доказательствам')
  } catch (e) {
    toast.error(e)
  } finally {
    recomputing.value = false
  }
}
</script>

<template>
  <div class="page">
    <div class="grid-side grid-side--narrow">
      <UiHero eyebrow="AI / Профиль экспертизы" :title="'Компетенции\nподтверждены.'" icon="shield">
        <button type="button" class="btn btn--grey btn--sm" style="margin-top: 20px" :class="{ 'is-loading': recomputing }" @click="recompute">
          <UiIcon name="spark" :size="14" /> Пересчитать по доказательствам
        </button>
      </UiHero>
      <UiStatTile :value="dev.avgScore" label="Общий индекс" tone="blue" />
    </div>

    <UiSkeleton v-if="loading" :rows="4" :height="70" />
    <DomainCompetenceList v-else-if="sorted.length" :items="sorted" />
    <UiEmpty v-else title="Категорий пока нет" text="Добавьте проекты, сертификаты или репозитории — AI сопоставит их с компетенциями, а оценку посчитает сервер." icon="spark">
      <NuxtLink to="/developer/profile" class="btn">Добавить доказательства</NuxtLink>
    </UiEmpty>

    <section v-if="weakest && weakest.score < 75" v-reveal class="card card--ice">
      <p class="eyebrow eyebrow--accent">✦ AI / Рекомендация</p>
      <h3 class="h2">Усилить «{{ weakest.name }}»</h3>
      <p style="margin: 0 0 16px">{{ weakest.aiRationale }} Добавьте проект или проверенный репозиторий по этой теме.</p>
      <NuxtLink to="/developer/profile" class="btn btn--dark">Добавить материалы</NuxtLink>
    </section>
  </div>
</template>
