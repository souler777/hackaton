<script setup lang="ts">
/** Company verification. The Gosuslugi exchange is a prototype stub: the server only stores companyVerified. */
definePageMeta({ layout: 'auth' })
useHead({ title: 'Верификация компании — Ключ' })

const auth = useAuthStore()
const toast = useToast()
const stage = ref<'idle' | 'connecting' | 'ready'>(auth.companyVerified ? 'ready' : 'idle')
const busy = ref(false)
const company = ref(auth.user?.companyName || '')
const inn = ref('')
const innOk = computed(() => /^\d{10}$|^\d{12}$/.test(inn.value.trim()))

onMounted(() => {
  if (!auth.role) navigateTo('/onboarding/role', { replace: true })
})

function connect() {
  stage.value = 'connecting'
  setTimeout(() => (stage.value = 'ready'), 1400)
}

async function next() {
  if (!auth.role) return navigateTo('/onboarding/role')
  if (company.value.trim().length < 2) {
    toast.error('Укажите название компании')
    return
  }
  if (stage.value !== 'ready') {
    connect()
    return
  }
  busy.value = true
  try {
    await auth.saveOnboarding({ role: auth.role, workFormat: 'company', companyVerified: true })
    await auth.saveProfile({ companyName: company.value.trim() })
    navigateTo(auth.role === 'developer' ? '/onboarding/skills' : '/onboarding/done')
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div>
    <div class="gs">
      <div>
        <p class="eyebrow">Верификация компании</p>
        <h1 class="display title-in"><span><span>Подтвердите</span></span><span><span>бизнес</span></span></h1>
        <p class="lead">На платформе работают только юридические лица. Реквизиты получим через Госуслуги.</p>
        <div class="grid-2" style="margin-top: 22px; gap: 10px">
          <div class="field" style="margin: 0">
            <label for="company">Название компании</label>
            <input id="company" v-model="company" maxlength="300" placeholder="ООО «Ромашка»" autocomplete="organization" />
          </div>
          <div class="field" style="margin: 0">
            <label for="inn">ИНН</label>
            <input id="inn" v-model="inn" inputmode="numeric" maxlength="12" placeholder="10 или 12 цифр" />
            <p v-if="inn && !innOk" class="small" style="margin: 4px 0 0; color: var(--warn)">ИНН — 10 цифр у юрлица, 12 у ИП</p>
          </div>
        </div>
      </div>

      <div class="gs__card" :class="{ 'is-ready': stage === 'ready' }">
        <div class="row row--between">
          <span class="gs__rf">РФ</span>
          <span class="text-accent"><UiIcon name="lock" :size="24" /></span>
        </div>
        <span class="pill gs__secure">Безопасное соединение</span>
        <h2 class="gs__title">Госуслуги</h2>
        <p class="gs__org">{{ company || 'Ваша компания' }}<br />ИНН {{ inn ? `••••••${inn.slice(-4)}` : '—' }}</p>
        <Transition name="fade" mode="out-in">
          <p v-if="stage === 'ready'" key="ok" class="gs__status"><UiIcon name="check" :size="18" /> Данные готовы к проверке</p>
          <p v-else-if="stage === 'connecting'" key="wait" class="gs__status"><span class="gs__spin" /> Подключаемся…</p>
          <button v-else key="go" type="button" class="btn btn--dark btn--sm" @click="connect">Подключить Госуслуги</button>
        </Transition>
        <p class="small muted" style="margin: 10px 0 0">Прототип: обмен с ЕСИА имитируется</p>
      </div>
    </div>

    <div class="grid-2" style="margin-top: 28px">
      <div class="card">
        <div class="card__top">
          <p class="eyebrow">01 / Реквизиты</p>
          <span class="card__icon"><UiIcon name="doc" /></span>
        </div>
        <h3 class="h3">Что получим</h3>
        <ul class="ticks">
          <li>ИНН и ОГРН</li>
          <li>Юридический адрес</li>
          <li>Статус в ЕГРЮЛ</li>
        </ul>
      </div>
      <div class="card">
        <div class="card__top">
          <p class="eyebrow">02 / Безопасность</p>
          <span class="card__icon"><UiIcon name="shield" /></span>
        </div>
        <h3 class="h3">Защита данных</h3>
        <p class="caps text-accent" style="margin: 0 0 8px">TLS 1.3 · ГОСТ Р</p>
        <p class="small muted" style="margin: 0 0 10px">Канал Госуслуг. Реквизиты не уходят третьим лицам.</p>
        <div class="bar"><span style="width: 86%" /></div>
        <p class="small" style="margin: 8px 0 0">Высокий · банковский стандарт</p>
      </div>
    </div>

    <div class="row row--end" style="margin-top: 24px">
      <NuxtLink to="/onboarding/role" class="btn btn--grey">← Назад</NuxtLink>
      <button class="btn" :class="{ 'is-loading': busy || stage === 'connecting' }" type="button" @click="next">
        Продолжить <UiIcon name="arrow" :size="16" class="arrow" />
      </button>
    </div>
  </div>
</template>

<style scoped>
.gs {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 400px;
  gap: 28px;
  align-items: start;
}

.gs__card {
  padding: 26px 30px;
  border: 1px solid var(--frame);
  border-radius: var(--r);
  background: var(--surface-3);
  animation: rise 0.7s 0.1s var(--ease) both;
  transition: box-shadow 0.4s var(--ease);
}

.gs__card.is-ready {
  box-shadow: 0 0 0 4px var(--accent-soft);
}

.gs__rf {
  font-family: var(--font-display);
  font-size: 30px;
  font-weight: 700;
}

.gs__secure {
  margin: 18px 0;
  min-height: 42px;
  padding: 0 20px;
  background: #fff;
  color: var(--accent);
}

.gs__title {
  margin: 0 0 12px;
  font-family: var(--font-display);
  font-size: 40px;
  font-weight: 600;
  letter-spacing: -0.06em;
}

.gs__org {
  margin: 0 0 14px;
  font-size: 19px;
  line-height: 1.25;
}

.gs__status {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
  font-weight: 600;
}

.gs__status :deep(svg) {
  padding: 2px;
  border: 1.5px solid var(--accent);
  border-radius: 50%;
  color: var(--accent);
}

.gs__spin {
  width: 18px;
  height: 18px;
  border: 2px solid var(--accent);
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@media (max-width: 860px) {
  .gs {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
