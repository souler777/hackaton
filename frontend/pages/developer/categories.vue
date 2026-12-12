<script setup lang="ts">
import ExpertiseBoard from '~/components/domain/expertise/ExpertiseBoard.vue'

definePageMeta({ layout: 'developer' })
const store = useDeveloperStore()
</script>

<template>
  <div>
    <h1 class="dev-h1">Профиль экспертизы</h1>
    <ExpertiseBoard :items="store.categories" editable />
  </div>
</template>
