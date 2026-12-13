<script setup lang="ts">
definePageMeta({ layout: 'developer' })
useHead({ title: 'Кабинет разработчика — Ключ' })

const auth = useAuthStore()
const dev = useDeveloperStore()
const keys = useKeysStore()
const pilots = usePilotsStore()
const chats = useChatsStore()
const loading = ref(true)

onMounted(async () => {
  try {
    await Promise.all([dev.fetchMe(), dev.fetchOrders(), keys.fetchMine(), pilots.fetchAll(), dev.fetchDigest()])
  } catch (e) {
    useToast().error(e)
  } finally {
    loading.value = false
  }
})

/** a recommendation only for a real match: open or ours, and at least 30% */
const best = computed(
  () =>
    [...dev.orders]
      .filter((o) => o.access !== 'locked-by-other' && o.matchPercent >= 30)
      .sort((a, b) => b.matchPercent - a.matchPercent)[0],
)
const key = computed(() => keys.myActive[0])
const topCat = computed(() => [...dev.categories].sort((a, b) => b.score - a.score)[0])
const strong = computed(() => dev.orders.filter((o) => o.matchPercent >= 50 && o.access !== 'locked-by-other').length)
/** sparkline-like bars: match % of the feed */
const bars = computed(() => dev.orders.slice(0, 8).map((o) => Math.max(12, Math.round(o.matchPercent))))
const digest = computed(() => dev.digest.filter((d) => d.type !== 'role_swap_pending').slice(0, 3))
</script>

<template>
  <div class="page">
    <section class="card card--dark card--hero dh">
      <div>
        <p class="eyebrow" style="color: #8fb0ff">✦ AI обновил подборку</p>
        <h1 class="display title-in">
          <span><span>{{ auth.firstName || dev.me?.name?.split(' ')[0] || 'Привет' }},</span></span>
          <span><span>{{ best ? 'есть совпадение' : 'ищем совпадения' }}</span></span>
        </h1>
      </div>
      <div class="dh__tiles stagger">
        <NuxtLink to="/developer/profile" class="dh__tile dh__tile--light" aria-label="Доказательства"><UiIcon name="doc" :size="34" /></NuxtLink>
        <NuxtLink to="/developer/categories" class="dh__tile dh__tile--white" aria-label="Компетенции"><UiIcon name="spark" :size="34" /></NuxtLink>
        <span class="dh__tile dh__tile--blue">AI</span>
        <div class="dh__tile dh__tile--white dh__match">
          <span class="caps" style="font-size: 9px">Совпадение</span>
          <span class="num text-accent" style="font-size: 34px">{{ best ? Math.round(best.matchPercent) : 0 }}%</span>
        </div>
      </div>
    </section>

    <NuxtLink v-if="chats.unread" to="/developer/chats" class="card card--ice row row--between swap">
      <div class="row">
        <span class="swap__icon"><UiIcon name="chat" /></span>
        <div>
          <p class="caps text-accent" style="margin: 0">Новые сообщения</p>
          <p style="margin: 2px 0 0; font-weight: 600">{{ chats.unread }} {{ plural(chats.unread, ['непрочитанное', 'непрочитанных', 'непрочитанных']) }} от заказчиков</p>
        </div>
      </div>
      <span class="btn btn--sm">Открыть →</span>
    </NuxtLink>

    <UiSkeleton v-if="loading" :rows="2" :height="220" />
    <template v-else>
      <div class="grid-side">
        <section v-if="best" v-reveal class="card tile">
          <div>
            <p class="eyebrow eyebrow--accent">Новая рекомендация</p>
            <h2 class="display display--md text-accent" style="font-size: clamp(28px, 4vw, 52px)">{{ best.title }}</h2>
            <p class="lead" style="margin-top: 14px">{{ best.industry }} / {{ best.pain }}</p>
          </div>
          <div>
            <p class="caps" style="margin: 18px 0">
              {{ best.budget }} &nbsp;&nbsp; {{ best.deadline }} &nbsp;&nbsp; {{ best.access === 'exclusive-you' ? 'ваш ключ' : 'ключ свободен' }}
            </p>
            <NuxtLink :to="`/developer/orders/${best.id}`" class="btn btn--dark">Открыть заказ →</NuxtLink>
          </div>
        </section>
        <UiEmpty v-else title="Совпадений пока нет" text="Добавьте доказательства опыта — AI начнёт подбирать задачи." icon="search">
          <NuxtLink to="/developer/profile" class="btn">Добавить опыт</NuxtLink>
        </UiEmpty>

        <NuxtLink v-if="key" v-reveal="1" to="/developer/keys" class="card card--blue card--hover tile">
          <p class="eyebrow">Активный ключ · № {{ key.id.slice(-4).toUpperCase() }}</p>
          <svg class="key-ico" viewBox="0 0 140 56" fill="currentColor" aria-hidden="true">
            <path
              fill-rule="evenodd"
              d="M26 8a20 20 0 1 0 0 40 20 20 0 1 0 0-40zm0 12a8 8 0 1 1 0 16 8 8 0 1 1 0-16z"
            />
            <rect x="42" y="23" width="90" height="10" rx="5" />
            <rect x="88" y="30" width="7" height="14" rx="2" />
            <rect x="102" y="30" width="7" height="18" rx="2" />
            <rect x="116" y="30" width="7" height="12" rx="2" />
          </svg>
          <p class="caps" style="margin: 0">{{ key.painLabel }}</p>
          <div class="dh__timer">
            <UiCountdown :to="key.expiresAt" compact />
          </div>
        </NuxtLink>
        <section v-else v-reveal="1" class="card card--blue tile">
          <p class="eyebrow">Ключ</p>
          <svg class="key-ico" viewBox="0 0 140 56" fill="currentColor" aria-hidden="true">
            <path
              fill-rule="evenodd"
              d="M26 8a20 20 0 1 0 0 40 20 20 0 1 0 0-40zm0 12a8 8 0 1 1 0 16 8 8 0 1 1 0-16z"
            />
            <rect x="42" y="23" width="90" height="10" rx="5" />
            <rect x="88" y="30" width="7" height="14" rx="2" />
            <rect x="102" y="30" width="7" height="18" rx="2" />
            <rect x="116" y="30" width="7" height="12" rx="2" />
          </svg>
          <p style="margin: 0">Выполните работу, которую примет заказчик, — получите ключ на такие задачи на 14 дней.</p>
        </section>
      </div>

      <div class="grid-side">
        <section v-reveal="2" class="card card--dark">
          <p class="eyebrow">Статистика / сейчас</p>
          <div class="grid-2">
            <div class="inset dh__stat">
              <span class="caps" style="font-size: 14px">{{ strong }} {{ plural(strong, ['сильное совпадение', 'сильных совпадения', 'сильных совпадений']) }}</span>
              <div class="dh__bars">
                <i v-for="(b, i) in bars" :key="i" :style="{ height: `${b}%`, animationDelay: `${i * 60}ms` }" />
              </div>
            </div>
            <div class="inset dh__stat" style="justify-content: center; align-items: center">
              <span class="caps" style="font-size: 14px">{{ pilots.running.length }} в работе</span>
            </div>
          </div>
          <ul v-if="digest.length" class="list" style="margin-top: 10px">
            <li v-for="d in digest" :key="d.text" class="small" style="padding: 10px 0">✦ {{ d.text }}</li>
          </ul>
        </section>

        <NuxtLink v-reveal="3" to="/developer/categories" class="card card--grey card--hover tile">
          <div class="card__top">
            <p class="eyebrow eyebrow--accent">Моя экспертиза</p>
            <span class="card__icon"><UiIcon name="shield" /></span>
          </div>
          <template v-if="topCat">
            <h3 class="h2" style="font-size: 26px">{{ topCat.name }}</h3>
            <p class="caps" style="margin: 0 0 12px">{{ VERDICT[topCat.verdict] }} / {{ Math.round(topCat.score) }}</p>
            <div class="bar"><span :style="{ width: `${topCat.score}%` }" /></div>
          </template>
          <p v-else class="muted">Категорий пока нет</p>
          <p class="caps" style="margin: 16px 0 0">Все категории →</p>
        </NuxtLink>
      </div>
    </template>
  </div>
</template>

<style scoped>
.dh {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 240px;
  gap: 24px;
  align-items: center;
}

.dh__tiles {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.dh__tile {
  display: grid;
  place-items: center;
  min-height: 96px;
  border-radius: 16px;
  font-family: var(--font-display);
  font-size: 30px;
  font-weight: 600;
  transition: transform 0.35s var(--ease);
}

.dh__tile:hover {
  transform: translateY(-3px) rotate(-1deg);
}

.dh__tile--light {
  background: var(--accent-soft);
  color: var(--accent);
}

.dh__tile--white {
  background: #fff;
  color: var(--accent);
}

.dh__tile--blue {
  background: var(--accent);
  color: #fff;
}

.dh__match {
  align-content: center;
  justify-items: start;
  padding: 0 14px;
  color: var(--ink);
}

.swap__icon {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: var(--accent);
  color: #fff;
}

.key-ico {
  width: min(100%, 210px);
  height: auto;
  align-self: flex-start;
  animation: float 4s ease-in-out infinite;
}

.dh__timer {
  padding: 14px 16px;
  border-radius: 14px;
  background: var(--accent-ink);
}

.dh__stat {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 14px;
  min-height: 130px;
}

.dh__bars {
  display: flex;
  align-items: flex-end;
  gap: 6px;
  height: 56px;
}

.dh__bars i {
  flex: 1;
  border-radius: 3px 3px 0 0;
  background: #6d97ff;
  transform-origin: bottom;
  animation: bar-up 0.8s var(--ease) both;
}

@keyframes bar-up {
  from {
    transform: scaleY(0);
  }
}

@media (max-width: 860px) {
  .dh {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
