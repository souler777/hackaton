<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const pending = ref(false)
const error = ref('')

const skills = [
  { title: 'Автоматизация бизнес-процессов', meta: '4 проекта · код и сертификаты проверены', level: 'ЭКСПЕРТ', score: 94, filled: 10 },
  { title: 'AI-интеграции', meta: '3 проекта · код и сертификаты проверены', level: 'ПРОДВИНУТЫЙ', score: 86, filled: 9 },
  { title: 'Веб-разработка', meta: '5 проектов · код и сертификаты проверены', level: 'СРЕДНИЙ', score: 62, filled: 7 },
  { title: 'Аналитика данных', meta: '1 проект · код и сертификаты проверены', level: 'НАЧАЛЬНЫЙ', score: 38, filled: 4 },
] as const

onMounted(() => {
  if (!auth.isDeveloper) {
    navigateTo('/onboarding/role')
  }
})

async function enter() {
  pending.value = true
  error.value = ''
  try {
    if (auth.workFormat === 'company' && !auth.companyVerified) {
      auth.setVerified(true)
    }
    await auth.syncOnboarding()
    await navigateTo(auth.homePath)
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : 'Не удалось сохранить профиль'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <div class="reg-v2-expert-head">
    <div class="reg-v2-expert-title">
      <img class="badge-check" src="/figma-icons/badge-check.svg" alt="" />
      <p class="reg-v2-kicker">AI / ПРОФИЛЬ ЭКСПЕРТИЗЫ</p>
      <h1 class="reg-v2-title">Компетенции<br />подтверждены.</h1>
    </div>
    <div class="reg-v2-score-card">
      <b>82</b>
      <span>ОБЩИЙ<br />ИНДЕКС</span>
    </div>
  </div>

  <article v-for="(skill, index) in skills" :key="skill.title" class="reg-v2-skill">
    <span class="num">{{ String(index + 1).padStart(2, '0') }}</span>
    <div class="reg-v2-skill-info">
      <h3>{{ skill.title }}</h3>
      <p>{{ skill.meta }}</p>
    </div>
    <span class="reg-v2-skill-level">{{ skill.level }}</span>
    <div class="reg-v2-blocks" aria-hidden="true">
      <span v-for="n in 10" :key="n" :class="{ on: n <= skill.filled }" />
    </div>
    <span class="reg-v2-skill-score">{{ skill.score }}</span>
  </article>

  <p v-if="error" class="reg-v2-error">{{ error }}</p>

  <div class="reg-v2-actions">
    <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/onboarding/analyzing">← НАЗАД</NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="pending" @click="enter">
      {{ pending ? 'СОХРАНЯЕМ…' : 'ВОЙТИ В ПЛАТФОРМУ  →' }}
    </button>
  </div>
</template>