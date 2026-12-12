<script setup lang="ts">
import ProofBoard from '~/components/domain/proof/ProofBoard.vue'

definePageMeta({ layout: 'developer' })
const store = useDeveloperStore()
</script>

<template>
  <div>
    <p class="dev-kicker">Профиль</p>
    <h1 class="dev-h1">{{ store.me?.name }}</h1>
    <p v-if="store.me?.company" class="dev-muted" style="margin-top: -16px">{{ store.me.company }}</p>
    <ProofBoard />
  </div>
</template>
