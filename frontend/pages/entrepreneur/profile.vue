<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Профиль — Ключ' })

const auth = useAuthStore()
const tasks = useTasksStore()
const pilots = usePilotsStore()
const toast = useToast()

const editing = ref(false)
const saving = ref(false)
const form = reactive({ displayName: '', companyName: '', phone: '' })

function fill() {
  form.displayName = auth.user?.displayName || ''
  form.companyName = auth.user?.companyName || ''
  form.phone = auth.user?.phone || ''
}

onMounted(() => {
  fill()
  auth.fetchMe().then(fill).catch(() => undefined)
  tasks.fetchAll().catch(() => undefined)
  pilots.fetchAll().catch(() => undefined)
})

async function save() {
  if (!form.displayName.trim()) {
    toast.error('Укажите имя')
    return
  }
  saving.value = true
  try {
    await auth.saveProfile({
      displayName: form.displayName.trim(),
      companyName: form.companyName.trim() || null,
      phone: form.phone.trim() || null,
    })
    editing.value = false
    toast.ok('Профиль сохранён')
  } catch (e) {
    toast.error(e)
  } finally {
    saving.value = false
  }
}

function cancel() {
  fill()
  editing.value = false
}

const confirmed = computed(() => pilots.items.filter((p) => p.status === 'confirmed').length)

function logout() {
  auth.logout()
  navigateTo('/')
}
</script>

<template>
  <div class="page">
    <div class="pf">
      <div class="card card--dark pf__ava">
        <span>{{ auth.initials }}</span>
      </div>
      <section class="card card--hero">
        <div class="card__top">
          <p class="eyebrow">{{ auth.companyVerified ? 'Компания подтверждена' : 'Профиль заказчика' }}</p>
          <button v-if="!editing" type="button" class="btn btn--grey btn--sm" @click="editing = true">
            <UiIcon name="user" :size="14" /> Изменить
          </button>
        </div>
        <Transition name="fade" mode="out-in">
          <form v-if="editing" key="edit" class="stack" @submit.prevent="save">
            <div class="grid-2" style="gap: 10px">
              <div class="field" style="margin: 0">
                <label for="pf-name">Контактное лицо</label>
                <input id="pf-name" v-model="form.displayName" required maxlength="200" autocomplete="name" />
              </div>
              <div class="field" style="margin: 0">
                <label for="pf-company">Компания</label>
                <input id="pf-company" v-model="form.companyName" maxlength="300" placeholder="ООО «Ромашка»" autocomplete="organization" />
              </div>
              <div class="field" style="margin: 0">
                <label for="pf-phone">Телефон</label>
                <input id="pf-phone" v-model="form.phone" type="tel" maxlength="40" placeholder="+7 900 000-00-00" autocomplete="tel" />
              </div>
              <div class="field" style="margin: 0">
                <label>Email</label>
                <input :value="auth.email" disabled />
              </div>
            </div>
            <div class="row">
              <button type="submit" class="btn" :class="{ 'is-loading': saving }">Сохранить</button>
              <button type="button" class="btn btn--grey" @click="cancel">Отмена</button>
            </div>
          </form>
          <div v-else key="view">
            <h1 class="display display--md">{{ auth.displayName }}</h1>
            <p class="lead">
              {{ auth.user?.companyName || 'Компания не указана' }} · {{ auth.email }}<template v-if="auth.user?.phone"> · {{ auth.user.phone }}</template>
            </p>
          </div>
        </Transition>
      </section>
      <UiStatTile :value="tasks.items.length" label="Задач" tone="blue" />
    </div>

    <div class="grid-3">
      <section class="card">
        <p class="eyebrow">01 / Компания</p>
        <h3 class="h3">{{ auth.user?.companyName || 'Юридическое лицо' }}</h3>
        <p class="small muted" style="margin: 0">
          {{ auth.companyVerified ? 'Реквизиты подтверждены через Госуслуги' : 'Ждёт подтверждения' }}
        </p>
      </section>
      <section class="card">
        <p class="eyebrow">02 / Работы</p>
        <h3 class="h3">{{ pilots.running.length }} в работе · {{ confirmed }} принято</h3>
        <NuxtLink to="/entrepreneur/pilots" class="link small">Открыть →</NuxtLink>
      </section>
      <section class="card card--grey">
        <p class="eyebrow">03 / Аккаунт</p>
        <h3 class="h3">Роль: заказчик</h3>
        <button type="button" class="btn btn--dark btn--sm" style="margin-top: 8px" @click="logout">Выйти <UiIcon name="logout" :size="14" /></button>
      </section>
    </div>
  </div>
</template>

<style scoped>
.pf {
  display: grid;
  grid-template-columns: 190px minmax(0, 1fr) 200px;
  gap: 14px;
}

.pf__ava {
  display: flex;
  align-items: flex-start;
  border-radius: var(--r-lg);
}

.pf__ava span {
  font-family: var(--font-display);
  font-size: 72px;
  font-weight: 600;
  letter-spacing: -0.06em;
  line-height: 1;
}

@media (max-width: 900px) {
  .pf {
    grid-template-columns: minmax(0, 1fr);
  }
  .pf__ava {
    display: none;
  }
}
</style>
