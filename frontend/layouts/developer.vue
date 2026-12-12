<template>
  <div class="dev-shell">
    <header class="site-header">
      <div class="nav-shell">
        <UiBrandLogo to="/developer/orders" />
        <nav>
          <NuxtLink to="/developer/orders">Заказы</NuxtLink>
          <NuxtLink to="/developer/categories">Компетенции</NuxtLink>
          <NuxtLink to="/developer/keys">Ключи</NuxtLink>
          <NuxtLink to="/developer/pilots">Пилоты</NuxtLink>
          <NuxtLink to="/developer/notifications">
            Уведомления
            <b v-if="unread > 0">{{ unread }}</b>
          </NuxtLink>
          <NuxtLink to="/developer/profile">Профиль</NuxtLink>
        </nav>
        <NuxtLink to="/developer/profile" class="mini-profile">
          <span>МВ</span>
          <i />
        </NuxtLink>
      </div>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
const developer = useDeveloperStore()
const unread = computed(() => developer.unread)
</script>

<style scoped>
.dev-shell {
  min-height: 100vh;
  background: var(--black);
}

.nav-shell :deep(a:not(.logo):not(.mini-profile)) {
  color: #8c8c89;
  background: transparent;
  border: 0;
  border-right: 1px solid #262626;
  padding: 0 clamp(10px, 1.5vw, 25px);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 10px;
  letter-spacing: 0.08em;
  font-weight: 700;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  height: 100%;
  text-decoration: none;
}

.nav-shell :deep(a:not(.logo):not(.mini-profile):hover),
.nav-shell :deep(a.router-link-active:not(.logo):not(.mini-profile)) {
  color: white;
}

.nav-shell :deep(a.router-link-active:not(.logo):not(.mini-profile)) {
  background: #1e1e1e;
  border-radius: 99px;
  box-shadow: inset 0 0 0 1px #343434;
}

.nav-shell :deep(a b) {
  font-size: 8px;
  background: var(--white);
  color: var(--ink);
  border-radius: 50%;
  padding: 2px 5px;
  margin-left: 5px;
}
</style>
