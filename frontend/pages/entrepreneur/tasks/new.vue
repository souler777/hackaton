<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const tasks = useTasksStore()
const fileInput = ref<HTMLInputElement | null>(null)
const pending = ref(false)

async function buildOnSite() {
  if (pending.value) return
  pending.value = true
  try {
    const task = await tasks.createDraft()
    await navigateTo(`/entrepreneur/tasks/roadmap?id=${task.id}&step=1`)
  } finally {
    pending.value = false
  }
}

async function onFile(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file || pending.value) return
  pending.value = true
  try {
    const task = await tasks.fromUpload(file.name)
    await navigateTo(`/entrepreneur/tasks/roadmap?id=${task.id}&step=1`)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <section>
    <div class="page-title">
      <div class="eyebrow">НОВАЯ ЗАДАЧА</div>
      <h1>Как создать<br />ТЗ?</h1>
    </div>
    <div class="choice-row">
      <button type="button" :disabled="pending" :class="{ chosen: true }" @click="buildOnSite">
        <span>01</span>
        <h2>Собрать на сайте</h2>
        <p>Roadmap: проблема → боли → ограничения → KPI → условия</p>
      </button>
      <button type="button" :disabled="pending" @click="fileInput?.click()">
        <span>02</span>
        <h2>Залить файл</h2>
        <p>PDF / DOC — затем уточните шаги конструктора</p>
      </button>
    </div>
    <input ref="fileInput" type="file" hidden accept=".pdf,.doc,.docx,.txt,.md" @change="onFile" />
  </section>
</template>
