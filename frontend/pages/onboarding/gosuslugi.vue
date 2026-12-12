<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const ready = ref(auth.companyVerified)
const pending = ref(false)
const error = ref('')

function mockConnect() {
  ready.value = true
  auth.setVerified(true)
  auth.setDisplayName(auth.displayName || 'ООО «Северная линия»')
}

async function continueNext() {
  if (!ready.value) mockConnect()
  pending.value = true
  error.value = ''
  try {
    await auth.syncOnboarding()
    await navigateTo('/onboarding/done')
  } catch (e: unknown) {
    error.value = e instanceof Error ? e.message : 'Не удалось сохранить профиль'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <div class="reg-v2-verify-row">
    <div>
      <p class="reg-v2-kicker">ВЕРИФИКАЦИЯ КОМПАНИИ</p>
      <h1 class="reg-v2-title">Подтвердите<br />бизнес</h1>
      <p class="reg-v2-lead">Безопасно получим реквизиты через Госуслуги за пару минут.</p>
    </div>

    <div class="reg-v2-gos-card">
      <p class="rf">РФ</p>
      <img class="reg-v2-gos-lock" src="/figma-icons/lock-keyhole.svg" alt="" />
      <div class="reg-v2-secure-pill">БЕЗОПАСНОЕ СОЕДИНЕНИЕ</div>
      <h2>Госуслуги</h2>
      <div>
        <p style="margin: 0">ООО «Северная линия»</p>
        <p style="margin: 4px 0 0">ИНН ••••••••5291</p>
      </div>
      <div class="reg-v2-check-line">
        <img src="/figma-icons/circle-check.svg" alt="" />
        <span>Данные готовы к проверке</span>
      </div>
      <p class="reg-v2-gos-note">верифицироваться после</p>
      <button
        v-if="!ready"
        type="button"
        class="reg-v2-btn reg-v2-btn--ink"
        style="margin-top: auto"
        @click="mockConnect"
      >
        ПРИВЯЗАТЬ ГОСУСЛУГИ
      </button>
    </div>
  </div>

  <div class="reg-v2-widget-grid">
    <div class="reg-v2-widget">
      <div class="reg-v2-widget-head">
        <span>01 / РЕКВИЗИТЫ</span>
        <div class="reg-v2-widget-icon">
          <img src="/figma-icons/stacked-documents.svg" alt="" />
        </div>
      </div>
      <h3>Что получим</h3>
      <div class="reg-v2-widget-item"><i>✓</i> ИНН и ОГРН</div>
      <div class="reg-v2-widget-item"><i>✓</i> Юридический адрес</div>
      <div class="reg-v2-widget-item"><i>✓</i> Статус в ЕГРЮЛ</div>
    </div>
    <div class="reg-v2-widget">
      <div class="reg-v2-widget-head">
        <span>02 / SECURITY</span>
        <div class="reg-v2-widget-icon">
          <img src="/figma-icons/security-shield.svg" alt="" />
        </div>
      </div>
      <h3>Защита данных</h3>
      <p class="reg-v2-tls">TLS 1.3 · ГОСТ Р</p>
      <p style="margin: 0; font-size: 12px; color: var(--muted)">
        Канал Госуслуг. Реквизиты не уходят третьим лицам.
      </p>
      <div>
        <p style="margin: 0 0 5px; font-size: 9px; font-weight: 500; color: var(--muted)">УРОВЕНЬ ЗАЩИТЫ</p>
        <div class="reg-v2-meter"><span style="width: 75%" /></div>
        <p style="margin: 6px 0 0; font-size: 11px">Высокий · банк. стандарт</p>
      </div>
    </div>
  </div>

  <p v-if="error" class="reg-v2-error">{{ error }}</p>

  <div class="reg-v2-actions">
    <NuxtLink class="reg-v2-btn reg-v2-btn--ghost" to="/onboarding/format">← НАЗАД</NuxtLink>
    <button class="reg-v2-btn reg-v2-btn--primary" type="button" :disabled="pending" @click="continueNext">
      {{ pending ? 'СОХРАНЯЕМ…' : 'ПРОДОЛЖИТЬ  →' }}
    </button>
  </div>
</template>