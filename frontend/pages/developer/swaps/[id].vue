<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'Рокировка — Ключ' })
const route = useRoute()
</script>

<template>
  <DomainRoleSwap :swap-id="String(route.params.id)" side="developer_as_entrepreneur" />
</template>
