<script setup lang="ts">
definePageMeta({ layout: 'auth' })

const auth = useAuthStore()
const selected = ref<'entrepreneur' | 'developer' | null>(auth.role)

function pick(role: 'entrepreneur' | 'developer') {
  selected.value = role
}

function continueNext() {
  if (!selected.value) return
  auth.setRole(selected.value)
  navigateTo('/onboarding/format')
}
</script>

<template>
  <div>
    <p class="eyebrow">Начало работы</p>
    <h1 class="display">Кто вы в этой<br />экосистеме?</h1>

    <div class="grid-2" style="margin-top: 40px">
      <button
        type="button"
        class="card-select"
        :class="selected === 'entrepreneur' ? 'card-select--light card-select--active' : ''"
        @click="pick('entrepreneur')"
      >
        <div>
          <div class="card-select__meta">
            <img src="~/assets/brand/chart.svg" alt="" width="42" height="42" />
            <span>01</span>
          </div>
          <h3 style="margin-top: 80px">Предприниматель</h3>
          <p>Есть задача, которой нужен проверенный технологический ответ.</p>
        </div>
        <div class="card-select__cta">
          {{ selected === 'entrepreneur' ? 'Выбрано →' : 'Выбрать →' }}
        </div>
      </button>

      <button
        type="button"
        class="card-select"
        :class="selected === 'developer' ? 'card-select--light card-select--active' : ''"
        @click="pick('developer')"
      >
        <div>
          <div class="card-select__meta">
            <img src="~/assets/brand/grid.svg" alt="" width="42" height="42" />
            <span>02</span>
          </div>
          <h3 style="margin-top: 80px">Разработчик</h3>
          <p>Есть компетенции, чтобы решать реальные бизнес-проблемы.</p>
        </div>
        <div class="card-select__cta">
          {{ selected === 'developer' ? 'Выбрано →' : 'Выбрать →' }}
        </div>
      </button>
    </div>

    <div class="row row--end" style="margin-top: 40px">
      <button class="btn" type="button" :disabled="!selected" @click="continueNext">
        Продолжить
        <img src="~/assets/brand/arrow.svg" alt="" width="18" height="18" />
      </button>
    </div>
  </div>
</template>
