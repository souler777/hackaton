<script setup lang="ts">
definePageMeta({ layout: 'developer' })
const developer = useDeveloperStore()
const keys = useKeysStore()
const me = computed(() => developer.me)
const activeKey = computed(() => keys.activeFor(developer.meId)[0])
</script>

<template>
  <section class="expertise-page">
    <div class="section-head">
      <div>
        <div class="eyebrow">AI / ПРОФИЛЬ ЭКСПЕРТИЗЫ</div>
        <h1>Компетенции<br />подтверждены.</h1>
      </div>
      <div class="profile-score">
        <b>82</b>
        <span>ОБЩИЙ<br />ИНДЕКС</span>
      </div>
    </div>

    <div class="profile-hero" style="margin-bottom: 24px">
      <div class="avatar portrait">{{ (me?.name || 'МВ').slice(0, 2).toUpperCase() }}</div>
      <div>
        <span class="status success">ПРОФИЛЬ ПОДТВЕРЖДЁН</span>
        <h1 style="font-size: clamp(40px, 5vw, 64px)">
          {{ me?.name?.split(' ')[0] || 'Максим' }}<br />
          {{ me?.name?.split(' ').slice(1).join(' ') || 'Ветров' }}
        </h1>
        <p>AI-инженер. Автоматизирую сложные процессы и превращаю данные в измеримый бизнес-эффект.</p>
      </div>
      <div class="profile-score"><b>92</b><span>РЕЙТИНГ<br />ПЛАТФОРМЫ</span></div>
    </div>

    <div v-if="activeKey" class="active-key" style="margin-bottom: 24px">
      <div class="key-visual">
        <UiPixelIcon name="key" :size="110" />
        <span>{{ activeKey.id }}</span>
      </div>
      <div class="key-info">
        <span class="status success">АКТИВНЫЙ КЛЮЧ</span>
        <h2>{{ activeKey.painLabel }}</h2>
        <p>{{ activeKey.industry }}</p>
      </div>
      <div class="key-timer">
        <span>ОСТАЛОСЬ</span>
        <b>{{ activeKey.daysLeft }}</b>
        <small>ДНЕЙ</small>
      </div>
    </div>

    <NuxtLink class="wide-action" to="/developer/categories">
      ВСЕ КАТЕГОРИИ
      <span>ЭКСПЕРТИЗА</span>
      <UiPixelIcon name="arrow" />
    </NuxtLink>
  </section>
</template>
