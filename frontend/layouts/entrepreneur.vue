<script setup lang="ts">
import type { NavItem } from '~/types/ui'

const notifications = useNotificationsStore()
const chats = useChatsStore()

const items = computed<NavItem[]>(() => [
  { to: '/entrepreneur', label: 'Главная', exact: true },
  { to: '/entrepreneur/tasks', label: 'Мои задачи' },
  { to: '/entrepreneur/developers', label: 'Исполнители' },
  { to: '/entrepreneur/chats', label: 'Сообщения', badge: chats.unread || undefined },
  { to: '/entrepreneur/pilots', label: 'В работе' },
  { to: '/entrepreneur/profile', label: 'Профиль' },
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
