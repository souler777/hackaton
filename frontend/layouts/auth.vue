<template>
  <div>
    <header class="app-header">
      <NuxtLink to="/" class="app-header__brand">Код внедрения</NuxtLink>
      <span class="muted">Авторизация</span>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>
