<template>
  <div class="ent">
    <header class="ent-nav">
      <NuxtLink to="/entrepreneur/tasks" class="app-header__brand">
        <img src="~/assets/brand/key-mark.svg" alt="" width="36" height="36" />
        синтез
      </NuxtLink>

      <nav class="ent-nav__links">
        <NuxtLink to="/entrepreneur/tasks">Мои задачи</NuxtLink>
        <NuxtLink to="/entrepreneur/developers">Разработчики</NuxtLink>
        <NuxtLink to="/entrepreneur/pilots">Пилоты</NuxtLink>
        <NuxtLink to="/entrepreneur/notifications" class="ent-nav__notify">
          Уведомления
          <span class="ent-nav__badge">3</span>
        </NuxtLink>
        <NuxtLink to="/entrepreneur/profile">Профиль</NuxtLink>
      </nav>

      <div class="ent-nav__avatar" :title="auth.displayName || 'Профиль'">
        {{ initials }}
        <span class="ent-nav__dot" />
      </div>
    </header>

    <main class="app-main ent-main">
      <slot />
    </main>

    <footer class="ent-foot">
      <div class="app-header__brand" style="opacity: 0.65">
        <img src="~/assets/brand/key-mark.svg" alt="" width="36" height="36" />
        синтез
      </div>
      <p>
        AI-платформа для тех, кто решает<br />
        реальные бизнес-проблемы
      </p>
      <span>© 2025 / Москва</span>
    </footer>
  </div>
</template>

<script setup lang="ts">
const auth = useAuthStore()
const initials = computed(() => {
  const n = (auth.displayName || auth.email || 'АК').trim()
  const parts = n.split(/\s+/).filter(Boolean)
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase()
  return n.slice(0, 2).toUpperCase()
})
</script>

<style scoped>
.ent {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.ent-nav {
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 24px 24px 0;
  padding: 7px;
  border: 1px solid #333;
  border-radius: 99px;
  background: #0c0c0c;
  flex-wrap: wrap;
}

.ent-nav :deep(.app-header__brand) {
  flex-shrink: 0;
  height: 50px;
  padding: 0 16px 0 8px;
  letter-spacing: 0.12em;
}

.ent-nav__links {
  display: flex;
  flex: 1;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0;
}

.ent-nav__links a {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 50px;
  padding: 0 18px;
  color: #92928f;
  font-size: 10px;
  font-weight: 700;
  border-right: 1px solid #262626;
}

.ent-nav__links a:last-child {
  border-right: 0;
}

.ent-nav__links a.router-link-active,
.ent-nav__links a:hover {
  color: #f5f5f2;
}

.ent-nav__notify {
  gap: 8px;
}

.ent-nav__badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 16px;
  height: 16px;
  border-radius: 99px;
  background: #f5f5f2;
  color: #111;
  font-size: 8px;
}

.ent-nav__avatar {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 76px;
  height: 50px;
  border: 1px solid #333;
  border-radius: 99px;
  background: #151515;
  color: #f5f5f2;
  font-size: 10px;
  font-weight: 700;
}

.ent-nav__dot {
  position: absolute;
  right: 18px;
  width: 6px;
  height: 6px;
  border-radius: 99px;
  background: #c8ff3d;
}

.ent-main {
  flex: 1;
}

.ent-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 48px;
  padding: 30px 24px;
  border-top: 1px solid #333;
  color: #92928f;
  font-size: 8px;
  flex-wrap: wrap;
}

.ent-foot p {
  margin: 0;
  text-align: center;
  line-height: 1.4;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

@media (max-width: 900px) {
  .ent-nav__links a {
    border-right: 0;
  }
}
</style>
