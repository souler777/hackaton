<template>
  <div class="dev-shell">
    <header class="dev-top">
      <NuxtLink to="/developer" class="dev-logo"><i />синтез</NuxtLink>
      <nav class="dev-nav">
        <NuxtLink to="/developer/orders">Заказы</NuxtLink>
        <NuxtLink to="/developer/categories">Компетенции</NuxtLink>
        <NuxtLink to="/developer/keys">Ключи</NuxtLink>
        <NuxtLink to="/developer/pilots">Пилоты</NuxtLink>
        <NuxtLink to="/developer/notifications">
          Уведомления
          <span v-if="unread > 0" class="dev-badge">{{ unread }}</span>
        </NuxtLink>
        <NuxtLink to="/developer/profile">Профиль</NuxtLink>
      </nav>
      <NuxtLink to="/developer/profile" class="dev-avatar">МВ</NuxtLink>
    </header>
    <main class="dev-main">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
useHead({
  link: [
    {
      rel: 'stylesheet',
      href: 'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap',
    },
  ],
})

const developer = useDeveloperStore()
const unread = computed(() => developer.unread)
</script>

<style src="~/assets/css/developer.css"></style>
