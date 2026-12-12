<script setup lang="ts">
import { mockMatches } from '~/mocks/match'
import MatchCard from '~/components/domain/match/MatchCard.vue'

definePageMeta({ layout: 'entrepreneur' })

const route = useRoute()
const taskId = computed(() => String(route.query.taskId || ''))
const list = computed(() =>
  taskId.value ? mockMatches.filter((m) => m.taskId === taskId.value) : mockMatches,
)
</script>

<template>
  <div>
    <p class="eyebrow">Подбор</p>
    <h1 class="display">Разработчики</h1>
    <p class="muted" style="margin-bottom: 24px">
      Score и категории — мок. Профиль по ссылке рисует Dev на `/developers/[id]`.
    </p>
    <div class="stack">
      <MatchCard v-for="m in list" :key="`${m.taskId}-${m.developerId}`" :match="m" />
    </div>
  </div>
</template>
