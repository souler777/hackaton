<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
const auth = useAuthStore()
</script>

<template>
  <section>
    <div class="section-head">
      <div>
        <div class="eyebrow">ПРОФИЛЬ</div>
        <h1>{{ auth.displayName || 'Предприниматель' }}</h1>
      </div>
    </div>
    <div class="white-panel" style="padding: 32px; max-width: 640px">
      <p class="eyebrow">ДАННЫЕ</p>
      <p><b>Email</b> · {{ auth.email || '—' }}</p>
      <p><b>Роль</b> · {{ auth.role || '—' }}</p>
      <p><b>Формат</b> · {{ auth.workFormat || '—' }}</p>
      <p>
        <b>Компания</b> ·
        {{ auth.companyVerified ? 'верифицирована' : 'не требуется / не подтверждена' }}
      </p>
      <NuxtLink class="primary-btn" style="margin-top: 28px; display: inline-flex" to="/entrepreneur/tasks/new">
        НОВАЯ ЗАДАЧА
        <UiPixelIcon name="arrow" :size="18" />
      </NuxtLink>
    </div>
  </section>
</template>
