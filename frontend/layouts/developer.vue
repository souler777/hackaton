<script setup lang="ts">
import type { NavItem } from '~/types/ui'

const notifications = useNotificationsStore()

const items = computed<NavItem[]>(() => [
  { to: '/developer', label: 'Кабинет', exact: true },
  { to: '/developer/orders', label: 'Заказы' },
  { to: '/developer/categories', label: 'Мои категории' },
  { to: '/developer/keys', label: 'Ключи' },
  { to: '/developer/pilots', label: 'Пилоты' },
  { to: '/developer/profile', label: 'Профиль' },
])

onMounted(() => notifications.startPolling())
onBeforeUnmount(() => notifications.stopPolling())
</script>

<template>
  <div class="shell">
    <AppNav :items="items" home="/developer" />
    <main class="container shell__main">
      <slot />
    </main>
    <AppFooter home="/developer" />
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
