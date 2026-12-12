<script setup lang="ts">
import type { MatchItem } from '~/types/models'

/** One developer in the matching list (Figma «Подходящие разработчики»). */
const props = defineProps<{ match: MatchItem; taskId: string; index: number }>()

const names = useDevNames()
const tasks = useTasksStore()
const toast = useToast()
const busy = ref(false)

onMounted(() => names.load([props.match.developerId]))

const profile = computed(() => names.profile(props.match.developerId))
const name = computed(() => names.name(props.match.developerId))
const keys = computed(() => profile.value?.activeKeyIds.length ?? 0)
const proofs = computed(() => profile.value?.proofIds.length ?? 0)

async function invite() {
  busy.value = true
  try {
    const swap = await tasks.startRoleSwap(props.taskId, props.match.developerId)
    navigateTo(`/entrepreneur/swaps/${swap.id}`)
  } catch (e) {
    toast.error(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <article class="mr card card--hover">
    <span class="mr__n">{{ String(index + 1).padStart(2, '0') }}</span>
    <span class="mr__ava">{{ initialsOf(name) }}</span>
    <div class="mr__who">
      <h3 class="h3" style="margin: 0">{{ name }}</h3>
      <p class="caps muted" style="margin: 4px 0 0">{{ (match.categories || []).slice(0, 2).join(' / ') || profile?.company || 'разработчик' }}</p>
    </div>
    <div class="mr__facts">
      <p class="caps muted" style="margin: 0 0 2px; font-size: 10px">Подтверждено</p>
      <strong>{{ proofs }} {{ plural(proofs, ['доказательство', 'доказательства', 'доказательств']) }}</strong>
      <p class="small" style="margin: 0">{{ keys ? `${keys} ${plural(keys, ['активный ключ', 'активных ключа', 'активных ключей'])}` : 'ключ свободен' }}</p>
    </div>
    <span class="mr__pct num"><UiCountUp :value="Math.round(match.matchPercent)" />% <small>match</small></span>
    <div class="mr__act">
      <NuxtLink :to="`/developers/${match.developerId}?taskId=${taskId}`" class="btn btn--dark btn--sm">Профиль →</NuxtLink>
      <button type="button" class="btn btn--sm" :class="{ 'is-loading': busy }" @click="invite">Рокировка</button>
    </div>
    <p class="mr__why small muted">{{ match.rationale }}</p>
  </article>
</template>

<style scoped>
.mr {
  display: grid;
  grid-template-columns: 22px 48px minmax(0, 1.3fr) minmax(0, 1fr) 150px auto;
  align-items: center;
  gap: 14px;
  padding: 16px 20px;
}

.mr__n {
  color: var(--accent);
  font-size: 12px;
  font-weight: 800;
}

.mr__ava {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--dark);
  color: #fff;
  font-size: 14px;
  font-weight: 800;
  transition: background-color 0.3s;
}

.mr:hover .mr__ava {
  background: var(--accent);
}

.mr__pct {
  color: var(--accent);
  font-size: 30px;
  font-weight: 600;
  text-align: right;
  white-space: nowrap;
}

.mr__pct small {
  font-family: var(--font);
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.mr__act {
  display: flex;
  gap: 6px;
}

.mr__why {
  grid-column: 3 / -1;
  margin: 0;
}

@media (max-width: 960px) {
  .mr {
    grid-template-columns: 48px minmax(0, 1fr) auto;
  }
  .mr__n,
  .mr__facts {
    display: none;
  }
  .mr__act,
  .mr__why {
    grid-column: 1 / -1;
  }
}
</style>
