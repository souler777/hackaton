<script setup lang="ts">
import type { NavItem } from '~/types/ui'

const notifications = useNotificationsStore()
const chats = useChatsStore()

const items = computed<NavItem[]>(() => [
  { to: '/developer', label: 'Главная', exact: true },
  { to: '/developer/orders', label: 'Заказы' },
  { to: '/developer/chats', label: 'Сообщения', badge: chats.unread || undefined },
  { to: '/developer/pilots', label: 'В работе' },
  { to: '/developer/categories', label: 'Навыки' },
  { to: '/developer/keys', label: 'Ключи' },
  { to: '/developer/profile', label: 'Профиль' },
])

const live = useLiveSync()
onMounted(() => {
  notifications.startPolling(60000)
  chats.startPolling(60000)
  live.start()
})
onBeforeUnmount(() => {
  notifications.stopPolling()
  chats.stopPolling()
  live.stop()
})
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
