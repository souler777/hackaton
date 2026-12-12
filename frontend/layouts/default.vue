<template>
  <div>
    <header class="app-header">
      <UiBrandLogo />
      <nav class="app-header__nav">
        <NuxtLink to="/auth/login">Вход</NuxtLink>
        <NuxtLink class="btn" to="/auth/register">Регистрация</NuxtLink>
      </nav>
    </header>
    <main class="app-main">
      <slot />
    </main>
  </div>
</template>
