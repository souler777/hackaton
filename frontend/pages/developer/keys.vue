<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'Ваши ключи — Ключ' })

const keys = useKeysStore()
const auth = useAuthStore()
const toast = useToast()
const loading = ref(!keys.loaded)
const revoking = ref('')

onMounted(async () => {
  try {
    await keys.fetchMine()
  } catch (e) {
    toast.error(e)
  } finally {
    loading.value = false
  }
})

const active = computed(() => keys.myActive[0])
const LIFECYCLE = [
  { icon: 'key', label: 'Свободен' },
  { icon: 'check', label: 'Получен' },
  { icon: 'key', label: 'Активен' },
  { icon: 'lock', label: 'Отобран' },
  { icon: 'clock', label: 'Истёк' },
]
const lifeIndex = computed(() => (active.value ? 2 : keys.myHistory.length ? 3 : 0))

async function revoke(id: string) {
  revoking.value = id
  try {
    await keys.revoke(id)
    toast.info('Ключ отозван — похожие заказы снова открыты для всех')
  } catch (e) {
    toast.error(e)
  } finally {
    revoking.value = ''
  }
}
</script>

<template>
  <div class="page">
    <UiHero eyebrow="Ключи" :title="'Ваши ключи.'" sub="Ключ даётся за принятый результат: похожие задачи 14 дней видите только вы. Купить или передать нельзя." icon="key" />

    <UiSkeleton v-if="loading" :rows="2" :height="200" />
    <template v-else>
      <section v-if="active" class="card card--blue card--hero kb">
        <div class="kb__tile">
          <UiIcon name="key" :size="148" class="kb__ico" />
          <span class="caps">K—{{ active.id.slice(-4).toUpperCase() }}</span>
        </div>
        <div>
          <p class="eyebrow">Активен</p>
          <h2 class="display display--md">{{ active.painLabel }}</h2>
          <p class="caps" style="margin: 16px 0 4px; opacity: 0.85">{{ active.industry }}</p>
          <p class="caps" style="margin: 0 0 4px; opacity: 0.85">Подтверждённый эффект</p>
          <p class="caps" style="margin: 0; font-size: 18px">{{ active.confirmedEffect }}</p>
        </div>
        <div class="kb__timer">
          <div class="row row--between">
            <p class="caps muted" style="margin: 0">Осталось</p>
            <UiIcon name="clock" class="text-accent" />
          </div>
          <UiCountdown :to="active.expiresAt" />
          <p class="small muted" style="margin: 8px 0 0">
            {{ active.lastOrderTouchAt ? `Последний заход в заказ ${timeAgo(active.lastOrderTouchAt)}` : 'Открывайте эксклюзивные заказы, иначе ключ отзовут' }}
          </p>
          <button type="button" class="btn btn--danger btn--sm" style="margin-top: 12px" :class="{ 'is-loading': revoking === active.id }" @click="revoke(active.id)">
            Отказаться
          </button>
        </div>
      </section>
      <UiEmpty v-else title="Ключей нет" text="Выполните работу — когда заказчик примет результат, вы получите ключ на такие задачи на 14 дней." icon="key">
        <NuxtLink to="/developer/orders" class="btn">К заказам</NuxtLink>
      </UiEmpty>

      <div class="kl stagger">
        <div v-for="(s, i) in LIFECYCLE" :key="s.label" class="kl__item" :class="{ 'is-active': i === lifeIndex }">
          <span class="caps" style="font-size: 10px">{{ String(i + 1).padStart(2, '0') }}</span>
          <UiIcon :name="s.icon" :size="20" />
          <span class="caps">{{ s.label }}</span>
        </div>
      </div>

      <section v-if="keys.myActive.length > 1 || keys.myHistory.length" class="card">
        <div class="kt kt--head caps">
          <span>Ключ</span><span>Период</span><span>Результат</span><span>Статус</span>
        </div>
        <div v-for="k in [...keys.myActive.slice(1), ...keys.myHistory]" :key="k.id" class="kt">
          <span>{{ k.painLabel }}</span>
          <span>{{ shortDate(k.grantedAt) }} — {{ shortDate(k.expiresAt) }}</span>
          <span>{{ k.confirmedEffect }}</span>
          <span class="caps" :class="{ 'text-accent': !k.revoked && k.daysLeft > 0 }">
            {{ k.revoked ? 'Отозван' : k.daysLeft > 0 ? 'Активен' : 'Истёк' }}
          </span>
        </div>
      </section>
      <p class="small muted">Владелец: {{ auth.displayName }}</p>
    </template>
  </div>
</template>

<style scoped>
.kb {
  display: grid;
  grid-template-columns: 210px minmax(0, 1fr) 260px;
  gap: 24px;
  align-items: center;
}

.kb__tile {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  height: 220px;
  padding: 12px 14px 16px;
  border-radius: 22px;
  background: var(--dark);
}

.kb__ico {
  align-self: center;
  animation: float 4s ease-in-out infinite;
}

.kb__timer {
  padding: 20px;
  border-radius: 22px;
  background: #fff;
  color: var(--ink);
}

.kl {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 8px;
}

.kl__item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px;
  border-radius: 14px;
  background: var(--surface-3);
  transition: all 0.35s var(--ease);
}

.kl__item.is-active {
  background: var(--dark);
  color: #fff;
  transform: translateY(-4px);
}

.kt {
  display: grid;
  grid-template-columns: 1.4fr 1fr 1fr 0.6fr;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 10px;
}

.kt:nth-child(odd):not(.kt--head) {
  background: var(--surface-2);
}

.kt--head {
  background: var(--surface-3);
}

@media (max-width: 960px) {
  .kb {
    grid-template-columns: minmax(0, 1fr);
  }
  .kb__tile {
    height: 168px;
    width: 168px;
  }
  .kb__ico {
    width: 108px !important;
    height: 108px !important;
  }
  .kl {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .kt {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
