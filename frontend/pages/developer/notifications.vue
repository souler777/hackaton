<script setup lang="ts">
definePageMeta({ layout: 'developer' })
const store = useDeveloperStore()
</script>

<template>
  <div>
    <div class="dev-row">
      <h1 class="dev-h1">Уведомления</h1>
      <button class="dev-btn" type="button" @click="store.markAllNotices()">Прочитать все</button>
    </div>
    <ul class="dev-list">
      <li v-for="notice in store.notices" :key="notice.id" class="dev-card dev-row">
        <span :class="{ 'dev-muted': notice.read }">{{ notice.text }}</span>
        <button v-if="!notice.read" class="dev-btn" type="button" @click="store.markNotice(notice.id)">Ок</button>
        <span v-else class="dev-pill">прочитано</span>
      </li>
    </ul>
  </div>
</template>
