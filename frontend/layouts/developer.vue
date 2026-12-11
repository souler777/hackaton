<template>
  <div>
    <header class="app-header">
      <NuxtLink to="/developer/orders" class="app-header__brand">Код внедрения</NuxtLink>
      <nav class="app-header__nav">
        <NuxtLink to="/developer/orders">Заказы</NuxtLink>
        <NuxtLink to="/developer/categories">Мои категории</NuxtLink>
        <NuxtLink to="/developer/keys">Ключи</NuxtLink>
        <NuxtLink to="/developer/pilots">Пилоты</NuxtLink>
        <NuxtLink to="/developer/notifications">
          Уведомления
          <span v-if="badge > 0" class="badge">{{ badge }}</span>
        </NuxtLink>
        <NuxtLink to="/developer/profile">Профиль</NuxtLink>
      </nav>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
/** Phase 0 stub badge — Phase 1B may wire real notifications */
const badge = ref(0)
</script>

<style scoped>
.badge {
  display: inline-block;
  margin-left: 4px;
  padding: 0 6px;
  border-radius: 999px;
  background: var(--color-accent);
  color: #fff;
  font-size: 12px;
}
</style>
