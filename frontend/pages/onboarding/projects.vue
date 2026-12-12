<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const uploaded = ref(true)
const fileInput = ref<HTMLInputElement | null>(null)

onMounted(() => {
  if (!auth.isDeveloper) {
    navigateTo('/onboarding/role')
  }
})

function pickFiles() {
  fileInput.value?.click()
}

function onFilesChange() {
  uploaded.value = true
}

function continueNext() {
  navigateTo('/onboarding/analyzing')
}
</script>

<template>
  <p class="reg-v2-kicker">ДОКАЗАТЕЛЬСТВА ОПЫТА</p>
  <h1 class="reg-v2-title">Покажите, что<br />вы умеете</h1>
  <p class="reg-v2-lead">AI проверит материалы и составит профиль компетенций.</p>

  <div class="reg-v2-dropzone" @click="pickFiles">
    <img src="/figma-icons/cloud-upload.svg" alt="" />
    <h2>Перетащите проекты сюда</h2>
    <p>PDF, ZIP, ссылки на GitHub, сертификаты · до 100 МБ</p>
    <button type="button" class="reg-v2-btn reg-v2-btn--ink" @click.stop="pickFiles">ВЫБРАТЬ ФАЙЛЫ</button>
    <input ref="fileInput" type="file" multiple hidden @change="onFilesChange" />
  </div>

  <div v-if="uploaded" class="reg-v2-file-row">
    <img src="/figma-icons/file-text.svg" alt="" />
    <div class="meta">
      portfolio_2024.pdf
      <small>4,2 МБ · загружено</small>
    </div>
    <span class="reg-v2-badge reg-v2-badge--ok">ГОТОВО</span>
  </div>

  <div class="reg-v2-actions">
    <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/onboarding/format">← НАЗАД</NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="!uploaded" @click="continueNext">
      ПРОДОЛЖИТЬ  →
    </button>
  </div>
</template>