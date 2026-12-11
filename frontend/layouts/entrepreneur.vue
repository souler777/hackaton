<template>
  <div>
    <header class="app-header">
      <NuxtLink to="/entrepreneur/tasks" class="app-header__brand">Код внедрения</NuxtLink>
      <nav class="app-header__nav">
        <NuxtLink to="/entrepreneur/tasks">Мои задачи</NuxtLink>
        <NuxtLink to="/entrepreneur/developers">Разработчики</NuxtLink>
        <NuxtLink to="/entrepreneur/pilots">Пилоты</NuxtLink>
        <NuxtLink to="/entrepreneur/notifications">Уведомления</NuxtLink>
        <NuxtLink to="/entrepreneur/profile">Профиль</NuxtLink>
      </nav>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>
