<script setup lang="ts">
definePageMeta({ layout: 'admin' })
</script>

<template>
  <div>
    <p class="eyebrow">CHATS</p>
    <h1 class="display">Рисковые чаты</h1>
    <p class="lead" style="margin-top: 16px; max-width: 540px">
      Эскалация на событии сообщения: словарь риска → накопление → порог 60% или critical.
      Клиент не долбит API каждую секунду.
    </p>
    <NuxtLink class="btn" style="margin-top: 32px" to="/admin">← К общей очереди</NuxtLink>
  </div>
</template>
