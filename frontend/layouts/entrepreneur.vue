<script setup lang="ts">
import type { NavItem } from '~/types/ui'

const items: NavItem[] = [
  { to: '/entrepreneur', label: 'Кабинет', exact: true },
  { to: '/entrepreneur/tasks', label: 'Мои задачи' },
  { to: '/entrepreneur/developers', label: 'Разработчики' },
  { to: '/entrepreneur/pilots', label: 'Пилоты' },
  { to: '/entrepreneur/profile', label: 'Профиль' },
]

const notifications = useNotificationsStore()
onMounted(() => notifications.startPolling())
onBeforeUnmount(() => notifications.stopPolling())
</script>

<template>
  <div class="shell">
    <AppNav :items="items" home="/entrepreneur" />
    <main class="container shell__main">
      <slot />
    </main>
    <AppFooter home="/entrepreneur" />
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.shell__main {
  flex: 1;
}
</style>
