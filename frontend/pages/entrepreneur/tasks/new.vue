<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const tasks = useTasksStore()
const fileInput = ref<HTMLInputElement | null>(null)

function buildOnSite() {
  const task = tasks.createDraft()
  navigateTo(`/entrepreneur/tasks/roadmap?id=${task.id}`)
}

function onFile(e: Event) {
  const input = e.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  const task = tasks.fromUpload(file.name)
  navigateTo(`/entrepreneur/tasks/roadmap?id=${task.id}`)
}
</script>

<template>
  <div>
    <p class="eyebrow">Новая задача</p>
    <h1 class="display">Как создать ТЗ?</h1>
    <div class="grid-2" style="margin-top: 32px">
      <button type="button" class="card-select card-select--light" @click="buildOnSite">
        <div>
          <div class="card-select__meta"><span>01</span></div>
          <h3 style="margin-top: 48px">Собрать на сайте</h3>
          <p>Roadmap: проблема → боли → ограничения → результат → KPI</p>
        </div>
        <div class="card-select__cta">Выбрать →</div>
      </button>
      <button type="button" class="card-select" @click="fileInput?.click()">
        <div>
          <div class="card-select__meta"><span>02</span></div>
          <h3 style="margin-top: 48px">Залить файл</h3>
          <p>Загрузите готовое ТЗ — затем уточните шаги roadmap</p>
        </div>
        <div class="card-select__cta">Загрузить →</div>
      </button>
    </div>
    <input ref="fileInput" type="file" hidden accept=".pdf,.doc,.docx,.txt,.md" @change="onFile" />
  </div>
</template>
