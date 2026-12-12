<template>
  <div class="ent">
    <header class="site-header">
      <div class="nav-shell">
        <UiBrandLogo to="/entrepreneur/tasks" />
        <nav>
          <NuxtLink to="/entrepreneur/tasks" :class="{ active: isActive('/entrepreneur/tasks') }">
            Мои задачи
          </NuxtLink>
          <NuxtLink
            to="/entrepreneur/developers"
            :class="{ active: isActive('/entrepreneur/developers') }"
          >
            Разработчики
          </NuxtLink>
          <NuxtLink to="/entrepreneur/pilots" :class="{ active: isActive('/entrepreneur/pilots') }">
            Пилоты
          </NuxtLink>
          <NuxtLink
            to="/entrepreneur/notifications"
            :class="{ active: isActive('/entrepreneur/notifications') }"
          >
            Уведомления
            <b>3</b>
          </NuxtLink>
          <NuxtLink
            to="/entrepreneur/profile"
            :class="{ active: isActive('/entrepreneur/profile') }"
          >
            Профиль
          </NuxtLink>
        </nav>
        <div class="mini-profile" :title="auth.displayName || 'Профиль'">
          <span>{{ initials }}</span>
          <i />
        </div>
      </div>
    </header>

    <main class="app-main ent-main">
      <slot />
    </main>

    <footer class="landing-footer" style="margin-top: auto">
      <UiBrandLogo to="/entrepreneur/tasks" />
      <p>AI-ПЛАТФОРМА ИЗМЕРИМЫХ<br />БИЗНЕС-РЕЗУЛЬТАТОВ</p>
      <span>© 2025 / МОСКВА</span>
    </footer>
  </div>
</template>

<script setup lang="ts">
const auth = useAuthStore()
const route = useRoute()

const initials = computed(() => {
  const n = (auth.displayName || auth.email || 'АК').trim()
  const parts = n.split(/\s+/).filter(Boolean)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return n.slice(0, 2).toUpperCase()
})

function isActive(path: string) {
  return route.path === path || route.path.startsWith(path + '/')
}
</script>

<style scoped>
.ent {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--black);
}

.ent-main {
  flex: 1;
}

.nav-shell :deep(a) {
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

.nav-shell :deep(a:hover),
.nav-shell :deep(a.active),
.nav-shell :deep(a.router-link-active) {
  color: white;
}

.nav-shell :deep(a.active),
.nav-shell :deep(a.router-link-active) {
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
