<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Новая задача — Ключ' })

const tasks = useTasksStore()
const toast = useToast()
const fileInput = ref<HTMLInputElement | null>(null)
const uploading = ref(false)
const dragging = ref(false)

async function upload(file?: File | null) {
  if (!file) return
  uploading.value = true
  try {
    const task = await tasks.upload(file)
    toast.ok('ТЗ разобрано. Проверьте шаги конструктора.')
    navigateTo(`/entrepreneur/tasks/compose?id=${task.id}`)
  } catch (e) {
    toast.error(e)
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <div class="page">
    <UiHero eyebrow="Конструктор ТЗ / AI" :title="'Как создадим\nзадачу?'" sub="Соберите ТЗ по шагам с подсказками AI или загрузите готовый документ — AI разберёт его по полям." icon="spark" />

    <div class="grid-2 stagger">
      <NuxtLink to="/entrepreneur/tasks/compose" class="choice is-active">
        <span class="choice__top">01 <UiIcon name="spark" :size="28" /></span>
        <h3>Собрать на сайте</h3>
        <p>Проблема → боли → ограничения → KPI → условия. AI подсказывает на каждом шаге.</p>
        <span class="choice__cta">Начать →</span>
      </NuxtLink>
      <button
        type="button"
        class="choice"
        :class="{ 'is-over': dragging }"
        :disabled="uploading"
        @click="fileInput?.click()"
        @dragover.prevent="dragging = true"
        @dragleave="dragging = false"
        @drop.prevent="dragging = false; upload($event.dataTransfer?.files?.[0])"
      >
        <span class="choice__top">02 <UiIcon name="upload" :size="28" /></span>
        <h3>{{ uploading ? 'Разбираем файл…' : 'Загрузить файл' }}</h3>
        <p>DOCX, TXT или MD — AI разложит текст по шагам. Перетащите документ сюда или выберите на диске.</p>
        <span class="choice__cta">
          <template v-if="uploading"><span class="dot dot--live" /> AI читает документ</template>
          <template v-else>Загрузить →</template>
        </span>
      </button>
    </div>
    <input ref="fileInput" type="file" hidden accept=".txt,.md,.csv,.docx" @change="upload(($event.target as HTMLInputElement).files?.[0])" />
  </div>
</template>

<style scoped>
.choice.is-over {
  background: var(--accent-soft);
  border-color: var(--accent);
}
</style>
