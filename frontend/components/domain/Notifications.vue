<script setup lang="ts">
import type { AppNotification } from '~/types/models'

/** Notifications screen (Figma «Уведомления»): hero + dark counter tile + event list with actions. */
const props = defineProps<{ role: 'entrepreneur' | 'developer' }>()

const store = useNotificationsStore()
const toast = useToast()
const loading = ref(!store.loaded)

onMounted(async () => {
  await store.fetch()
  loading.value = false
})

const home = computed(() => `/${props.role}`)

type Meta = { tag: string; icon: string; action?: string; to?: string }
function meta(n: AppNotification): Meta {
  const t = n.type
  const ent = props.role === 'entrepreneur'
  if (t.startsWith('chat')) return { tag: 'Сообщение', icon: 'chat', action: 'Открыть переписку', to: `${home.value}/chats` }
  if (t.startsWith('pilot')) return { tag: 'Работа / статус', icon: 'pulse', action: 'Ход работы', to: `${home.value}/pilots` }
  if (t.startsWith('role_swap')) return { tag: 'Переписка', icon: 'chat', action: 'К сообщениям', to: `${home.value}/chats` }
  if (t.startsWith('key')) return { tag: 'Ключ', icon: 'key', action: ent ? undefined : 'Мои ключи', to: ent ? undefined : '/developer/keys' }
  if (t === 'order_match') return { tag: 'Заказ / совпадение', icon: 'search', action: 'Смотреть заказы', to: '/developer/orders' }
  if (t.startsWith('task') || t.startsWith('silence')) return { tag: 'Задача / срок', icon: 'clock', action: 'Мои задачи', to: '/entrepreneur/tasks' }
  return { tag: 'Событие', icon: 'bell' }
}

async function open(n: AppNotification) {
  try {
    await store.markRead(n.id)
  } catch (e) {
    toast.error(e)
  }
  const to = meta(n).to
  if (to) navigateTo(to)
}

async function readAll() {
  await store.markAll()
  toast.ok('Все уведомления прочитаны')
}
</script>

<template>
  <div class="page">
    <div class="grid-side grid-side--narrow">
      <UiHero
        :eyebrow="role === 'entrepreneur' ? 'Кабинет предпринимателя / события' : 'Кабинет разработчика / события'"
        eyebrow-accent
        title="Уведомления"
        size="md"
        :sub="role === 'entrepreneur' ? 'Обновления по задачам, сообщениям и работам.' : 'Совпадения, сообщения, работы и ключи.'"
      />
      <section class="card card--dark tile">
        <p class="eyebrow" style="color: #8fb0ff">✦ Входящие</p>
        <span class="big-num"><UiCountUp :value="store.unread" /></span>
        <p class="caps" style="margin: 0">{{ plural(store.unread, ['новое уведомление', 'новых уведомления', 'новых уведомлений']) }}</p>
      </section>
    </div>

    <section class="card" style="padding: 0; overflow: hidden">
      <div class="row row--between nt__head">
        <h2 class="h2" style="margin: 0">Последние обновления</h2>
        <div class="row">
          <span class="caps muted">{{ store.items.length }} {{ plural(store.items.length, ['событие', 'события', 'событий']) }}</span>
          <button v-if="store.unread" type="button" class="btn btn--grey btn--sm" @click="readAll">Прочитать все</button>
        </div>
      </div>
      <UiSkeleton v-if="loading" :rows="3" :height="80" style="padding: 18px" />
      <TransitionGroup v-else-if="store.items.length" name="list" tag="ul" class="list nt__list">
        <li v-for="n in store.items" :key="n.id" class="nt" :class="{ 'is-read': n.read }">
          <span class="nt__icon"><UiIcon :name="meta(n).icon" :size="20" /></span>
          <div class="nt__body">
            <p class="caps text-accent" style="margin: 0 0 4px; font-size: 10px">{{ meta(n).tag }} · {{ timeAgo(n.createdAt) }}</p>
            <p class="nt__text">{{ n.text }}</p>
          </div>
          <div class="nt__side">
            <span v-if="!n.read" class="pill pill--accent">Новое</span>
            <button v-if="meta(n).to" type="button" class="btn btn--dark btn--sm" @click="open(n)">{{ meta(n).action }} →</button>
            <button v-else-if="!n.read" type="button" class="btn btn--grey btn--sm" @click="store.markRead(n.id)">Прочитано</button>
          </div>
        </li>
      </TransitionGroup>
      <div v-else style="padding: 18px">
        <UiEmpty title="Тишина" text="Здесь появятся новые сообщения, совпадения и статусы работ." icon="bell" />
      </div>
    </section>
  </div>
</template>

<style scoped>
.nt__head {
  padding: 20px 24px;
  border-bottom: 1px solid var(--line);
}

.nt__list > li {
  padding: 18px 24px;
}

.nt {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto;
  gap: 16px;
  align-items: center;
  transition: background-color 0.25s;
}

.nt:hover {
  background: #fafaf8;
}

.nt.is-read {
  opacity: 0.6;
}

.nt__icon {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: var(--accent-soft);
  color: var(--accent);
}

.nt__text {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  line-height: 1.35;
}

.nt__side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}

@media (max-width: 640px) {
  .nt {
    grid-template-columns: 44px minmax(0, 1fr);
  }
  .nt__side {
    grid-column: 1 / -1;
    flex-direction: row;
    justify-content: flex-start;
  }
}
</style>
