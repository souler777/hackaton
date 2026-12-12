<script setup lang="ts">
definePageMeta({ layout: 'entrepreneur' })

const auth = useAuthStore()
const name = ref(auth.displayName)

function save() {
  auth.setDisplayName(name.value)
}
</script>

<template>
  <div>
    <p class="eyebrow">Профиль</p>
    <h1 class="display">Данные заказчика</h1>
    <div class="panel" style="max-width: 520px">
      <div class="field">
        <label>Имя / компания</label>
        <input v-model="name" type="text" @change="save" />
      </div>
      <div class="field">
        <label>Email</label>
        <input :value="auth.email" type="email" disabled />
      </div>
      <div class="row">
        <span class="badge">роль: {{ auth.role || '—' }}</span>
        <span class="badge">формат: {{ auth.workFormat || '—' }}</span>
        <span class="badge" :class="auth.companyVerified ? 'badge--ok' : ''">
          Госуслуги: {{ auth.companyVerified ? 'верифицировано' : 'нет' }}
        </span>
      </div>
      <div class="row" style="margin-top: 24px">
        <button class="btn" type="button" @click="save">Сохранить</button>
        <button class="btn btn--ghost" type="button" @click="auth.logout(); navigateTo('/')">
          Выйти
        </button>
      </div>
    </div>
  </div>
</template>
