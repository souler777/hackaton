<template>
  <div>
    <header class="app-header">
      <NuxtLink to="/" class="app-header__brand">Код внедрения</NuxtLink>
      <nav class="app-header__nav">
        <NuxtLink to="/auth/login">Вход</NuxtLink>
        <NuxtLink to="/auth/register">Регистрация</NuxtLink>
      </nav>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>
