<script setup lang="ts">
definePageMeta({ layout: 'developer' })
const items = [
  { t: '24 МАЯ / 14:20', h: 'Заказчик подтвердил этап 02', p: 'Можно переходить к финальному KPI.' },
  { t: '23 МАЯ / 09:10', h: 'Новое совпадение 94%', p: 'Проблема по предиктивной аналитике.' },
  { t: '21 МАЯ / 18:40', h: 'Ключ обновлён', p: 'Осталось 14 дней эксклюзива.' },
]
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <div class="eyebrow">УВЕДОМЛЕНИЯ</div>
        <h1>Что горит<br />сегодня.</h1>
      </div>
    </div>
    <div class="pilot-log">
      <div v-for="n in items" :key="n.h">
        <span>{{ n.t }}</span>
        <h3>{{ n.h }}</h3>
        <p>{{ n.p }}</p>
      </div>
    </div>
  </section>
</template>
