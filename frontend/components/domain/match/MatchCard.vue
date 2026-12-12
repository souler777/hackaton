<script setup lang="ts">
import type { MatchMock } from '~/mocks/match'

defineProps<{ match: MatchMock }>()
</script>

<template>
  <article class="task-card">
    <div class="row" style="justify-content: space-between; margin-bottom: 12px">
      <strong>{{ match.name }}</strong>
      <span class="badge badge--ok">{{ match.matchPercent }}% match</span>
    </div>
    <p class="muted" style="margin: 0 0 12px; line-height: 1.5">{{ match.rationale }}</p>
    <div class="row" style="margin-bottom: 16px">
      <span v-for="c in match.categories" :key="c" class="badge">{{ c }}</span>
    </div>
    <NuxtLink class="btn btn--ghost" :to="`/developers/${match.developerId}`">
      Открыть профиль →
    </NuxtLink>
  </article>
</template>
