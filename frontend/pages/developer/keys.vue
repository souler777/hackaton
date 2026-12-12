<script setup lang="ts">
import KeyBoard from '~/components/domain/keys/KeyBoard.vue'

definePageMeta({ layout: 'developer' })
const developer = useDeveloperStore()
const keys = useKeysStore()
const active = computed(() => keys.activeFor(developer.meId))
const history = computed(() => keys.historyFor(developer.meId))
</script>

<template>
  <div>
    <h1 class="dev-h1">Ваши ключи.</h1>
    <KeyBoard :active="active" :history="history" editable />
  </div>
</template>
