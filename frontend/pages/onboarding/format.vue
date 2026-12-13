<script setup lang="ts">
/** The «solo / company» choice is gone: only legal entities work on the platform. Old links land on verification. */
definePageMeta({ layout: 'auth' })
onMounted(() => navigateTo('/onboarding/gosuslugi', { replace: true }))
</script>

<template>
  <UiSkeleton :rows="2" :height="80" />
</template>
