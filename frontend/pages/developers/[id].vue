<script setup lang="ts">
import ExpertiseBoard from '~/components/domain/expertise/ExpertiseBoard.vue'

definePageMeta({ layout: 'default' })

const route = useRoute()
const developer = useDeveloperStore()
const keys = useKeysStore()

const person = computed(() => developer.byId(String(route.params.id)))
const proofs = computed(() => person.value ? developer.proofsFor(person.value.id) : [])
const categories = computed(() => (person.value?.id === developer.meId ? developer.categories : []))
const activeKeys = computed(() => person.value ? keys.activeFor(person.value.id) : [])
const initials = computed(() =>
  (person.value?.name ?? '?')
    .split(' ')
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase(),
)
</script>

<template>
  <div class="dev-public dev-shell">
    <NuxtLink to="/entrepreneur/developers">← к списку заказчика</NuxtLink>
    <template v-if="person">
      <div class="dev-row" style="margin-top: 28px">
        <div style="display: flex; gap: 16px; align-items: center">
          <div class="dev-avatar" style="width: 72px; height: 72px; font-size: 22px">{{ initials }}</div>
          <div>
            <p class="dev-kicker">Публичный профиль</p>
            <h1 class="dev-h1" style="margin: 0">{{ person.name }}</h1>
            <p v-if="person.company" class="dev-muted">{{ person.company }}</p>
          </div>
        </div>
      </div>
      <div class="dev-grid">
        <ExpertiseBoard v-if="categories.length" :items="categories" />
        <section v-else class="dev-card">
          <p class="dev-kicker">Компетенции</p>
          <p class="dev-muted">Категории этого профиля появятся после пересчёта доказательств.</p>
        </section>
        <section class="dev-card">
          <p class="dev-kicker">Кейсы</p>
          <ul class="dev-list">
            <li v-for="proof in proofs" :key="proof.id">
              <strong>{{ proof.title }}</strong>
              <p class="dev-muted">{{ proof.note }}</p>
            </li>
            <li v-if="!proofs.length" class="dev-muted">Кейсов нет.</li>
          </ul>
          <div v-if="activeKeys.length" style="margin-top: 18px">
            <p class="dev-kicker">Ключи</p>
            <p v-for="key in activeKeys" :key="key.id">{{ key.painLabel }} · {{ key.daysLeft }} дн. · {{ key.confirmedEffect }}</p>
          </div>
        </section>
      </div>
    </template>
    <p v-else class="dev-h1">Профиль не найден</p>
  </div>
</template>

<style src="~/assets/css/developer.css"></style>
<style>
.dev-public {
  margin: -1.5rem;
  padding: 28px;
  min-height: calc(100vh - 56px);
}
</style>
