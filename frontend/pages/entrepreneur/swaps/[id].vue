<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Рокировка — Ключ' })
const route = useRoute()
</script>

<template>
  <DomainRoleSwap :swap-id="String(route.params.id)" side="entrepreneur_as_developer" />
</template>
