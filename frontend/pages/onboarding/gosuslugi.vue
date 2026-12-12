<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const ready = ref(auth.companyVerified)

function mockConnect() {
  ready.value = true
  auth.setVerified(true)
  auth.setDisplayName(auth.displayName || 'ООО «Северная линия»')
}

function continueNext() {
  if (!ready.value) mockConnect()
  navigateTo('/onboarding/done')
}
</script>

<template>
  <div>
    <p class="eyebrow">Верификация компании</p>
    <h1 class="display">Подтвердите бизнес</h1>
    <p class="muted" style="max-width: 540px; line-height: 1.5">
      Безопасно получим реквизиты компании через Госуслуги. Это займёт около двух минут.
    </p>

    <div class="panel" style="max-width: 430px; margin-top: 40px">
      <div class="badge">Безопасное соединение</div>
      <h2 style="margin: 16px 0 8px; font-size: 2rem; letter-spacing: -0.04em">Госуслуги</h2>
      <p class="muted">ООО «Северная линия» · ИНН ••••••••5291</p>
      <hr style="border: 0; border-top: 1px solid var(--color-border); margin: 24px 0" />
      <p v-if="ready" class="badge badge--ok">Данные готовы к подтверждению</p>
      <button v-else class="btn" type="button" style="margin-top: 8px" @click="mockConnect">
        Привязать Госуслуги (мок)
      </button>
    </div>

    <div class="row row--end" style="margin-top: 40px">
      <NuxtLink class="btn btn--ghost" to="/onboarding/format">← Назад</NuxtLink>
      <button class="btn" type="button" @click="continueNext">Продолжить →</button>
    </div>
  </div>
</template>
