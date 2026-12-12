<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
const items = [
  { t: '24 МАЯ / 14:20', h: 'Разработчик добавил отчёт по этапу 02', p: 'Пилот «Прогнозирование остатков».' },
  { t: '23 МАЯ / 11:05', h: 'Найдено 6 разработчиков', p: 'Подборка обновлена после AI-анализа ТЗ.' },
  { t: '22 МАЯ / 16:30', h: 'Демо на модерации', p: 'Поддержка проверяет материалы до показа вам.' },
]
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <div class="eyebrow">УВЕДОМЛЕНИЯ</div>
        <h1>События<br />по задачам.</h1>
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
