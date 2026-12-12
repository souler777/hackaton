<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const notes = [
  { id: '1', text: 'Найдены 2 разработчика под задачу «Авторазбор претензий»', read: false },
  { id: '2', text: 'Пилот по прогнозу остатков ожидает подтверждения KPI', read: false },
]
</script>

<template>
  <div>
    <p class="eyebrow">Уведомления</p>
    <h1 class="display">Входящие</h1>
    <div class="stack">
      <article v-for="n in notes" :key="n.id" class="panel">
        <span class="badge" :class="n.read ? '' : 'badge--ok'">{{ n.read ? 'прочитано' : 'новое' }}</span>
        <p style="margin: 12px 0 0">{{ n.text }}</p>
      </article>
    </div>
  </div>
</template>
