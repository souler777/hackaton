<script setup lang="ts">
import type { DeveloperWork } from '~/types/models'

/** A developer's works on the profile: accepted ones are the strongest proof of experience. */
const props = defineProps<{ works: DeveloperWork[]; own?: boolean }>()

const accepted = computed(() => props.works.filter((w) => w.status === 'confirmed').length)
const TONE: Record<string, string> = { confirmed: 'pill--ok', failed: 'pill--warn', awaiting_confirm: 'pill--solid', active: 'pill--accent' }
</script>

<template>
  <section class="card">
    <div class="row row--between" style="margin-bottom: 14px">
      <div>
        <p class="eyebrow eyebrow--accent" style="margin: 0 0 6px">
          {{ own ? `Мои работы · ${works.length}` : `Выполненные работы · ${works.length}` }}
        </p>
        <h2 class="h2" style="margin: 0">{{ own ? 'Работы для заказчиков' : 'Результаты, которые приняли заказчики' }}</h2>
      </div>
      <span v-if="accepted" class="pill pill--ok">Принято: {{ accepted }}</span>
    </div>

    <div v-if="works.length" class="wl">
      <article v-for="w in works" :key="w.pilotId" class="wl__item">
        <div class="wl__top">
          <span class="pill" :class="TONE[w.status]">{{ PILOT_STATUS[w.status] }}</span>
          <span class="small muted">{{ shortDate(w.closedAt || w.startedAt) }}</span>
        </div>
        <h3 class="wl__title">{{ w.taskTitle }}</h3>
        <p v-if="w.industry" class="caps muted" style="margin: 0">{{ w.industry }}</p>
        <dl class="wl__facts">
          <dt>Цель</dt>
          <dd>{{ w.result || '—' }}</dd>
          <template v-if="w.confirmedEffect">
            <dt>Подтверждённый эффект</dt>
            <dd class="text-accent" style="font-weight: 700">{{ w.confirmedEffect }}</dd>
          </template>
        </dl>
        <p v-if="w.deliverables" class="small muted" style="margin: auto 0 0">Сдано файлов и ссылок: {{ w.deliverables }}</p>
        <NuxtLink v-if="own && ['active', 'awaiting_confirm'].includes(w.status)" to="/developer/pilots" class="link small">Открыть работу →</NuxtLink>
      </article>
    </div>
    <p v-else class="muted" style="margin: 0">
      {{ own ? 'Пока нет работ. Откликайтесь на заказы — принятые работы появятся здесь и в публичном профиле.' : 'Принятых работ пока нет.' }}
    </p>
  </section>
</template>

<style scoped>
.wl {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}

.wl__item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 190px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 20px;
}

.wl__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.wl__title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.04em;
}

.wl__facts {
  margin: 0;
}

.wl__facts dt {
  color: var(--muted);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

.wl__facts dd {
  margin: 0 0 6px;
  font-size: 14px;
  line-height: 1.4;
}
</style>
