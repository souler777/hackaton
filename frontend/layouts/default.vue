<template>
  <div>
    <header class="app-header">
      <NuxtLink to="/" class="app-header__brand">
        <img src="~/assets/brand/key-mark.svg" alt="" width="36" height="36" />
        синтез
      </NuxtLink>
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
