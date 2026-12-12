<template>
  <div class="admin-shell">
    <header class="site-header">
      <div class="nav-shell">
        <UiBrandLogo to="/admin" />
        <nav>
          <NuxtLink to="/admin">Очередь</NuxtLink>
          <NuxtLink to="/admin/demos">Демки</NuxtLink>
          <NuxtLink to="/admin/chats">Чаты</NuxtLink>
        </nav>
        <div class="mini-profile">
          <span>SP</span>
          <i />
        </div>
      </div>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.admin-shell {
  min-height: 100vh;
  background: var(--black);
}

.nav-shell :deep(a:not(.logo):not(.mini-profile)) {
  color: #8c8c89;
  padding: 0 20px;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 10px;
  letter-spacing: 0.08em;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  height: 100%;
  text-decoration: none;
  border-right: 1px solid #262626;
}

.nav-shell :deep(a.router-link-active:not(.logo)) {
  color: white;
  background: #1e1e1e;
  border-radius: 99px;
}
</style>
