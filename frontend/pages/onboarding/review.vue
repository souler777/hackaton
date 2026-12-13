<script setup lang="ts">
/** The single-review progress page is replaced by the queue on the projects step. Old links land there. */
definePageMeta({ layout: 'auth' })
const auth = useAuthStore()
onMounted(() => navigateTo(auth.onboardingDone && auth.role === 'developer' ? '/developer/profile' : '/onboarding/skills', { replace: true }))
</script>

<template>
  <UiSkeleton :rows="2" :height="80" />
</template>
