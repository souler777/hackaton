<script setup lang="ts">
import type { TaskStatus } from '~/types/models'

definePageMeta({ layout: 'entrepreneur' })
useHead({ title: 'Мои задачи — Ключ' })

const tasks = useTasksStore()
const filter = ref<'all' | 'draft' | 'live' | 'closed'>('all')

onMounted(() => tasks.fetchAll(true).catch((e) => useToast().error(e)))

const groups: Record<string, TaskStatus[]> = {
  draft: ['draft'],
  live: ['published', 'matching', 'in_pilot', 'frozen'],
  closed: ['done', 'expired'],
}

const list = computed(() => (filter.value === 'all' ? tasks.items : tasks.items.filter((t) => groups[filter.value].includes(t.status))))

function tone(status: TaskStatus) {
  if (status === 'matching' || status === 'published') return 'pill--accent'
  if (status === 'in_pilot') return 'pill--solid'
  if (status === 'done') return 'pill--ok'
  if (status === 'expired' || status === 'frozen') return 'pill--warn'
  return ''
}
</script>

<template>
  <div class="page">
    <UiHero eyebrow="Кабинет / задачи" title="Мои задачи" :sub="`${tasks.items.length} ${plural(tasks.items.length, ['задача', 'задачи', 'задач'])} в работе и архиве.`" icon="doc">
      <div class="row row--between" style="margin-top: 24px">
        <div class="chips">
          <button v-for="(label, key) in { all: 'Все', draft: 'Черновики', live: 'В работе', closed: 'Архив' }" :key="key" type="button" class="chip" :class="{ 'is-active': filter === key }" @click="filter = key as typeof filter">
            {{ label }}
          </button>
        </div>
        <NuxtLink to="/entrepreneur/tasks/new" class="btn">Новая задача <UiIcon name="plus" :size="16" /></NuxtLink>
      </div>
    </UiHero>

    <UiSkeleton v-if="tasks.loading && !tasks.loaded" :rows="3" :height="120" />
    <TransitionGroup v-else-if="list.length" name="list" tag="div" class="grid-2">
      <NuxtLink
        v-for="t in list"
        :key="t.id"
        :to="t.status === 'draft' ? `/entrepreneur/tasks/compose?id=${t.id}` : `/entrepreneur/tasks/${t.id}`"
        class="card card--hover task"
      >
        <div class="card__top">
          <span class="pill" :class="tone(t.status)">{{ TASK_STATUS[t.status] }}</span>
          <span v-if="t.publishedForced" class="pill pill--warn">Без одобрения AI</span>
          <span v-else-if="t.unrealistic" class="pill pill--warn">Нужно дописать</span>
        </div>
        <h3 class="h3">{{ t.title || 'Без названия' }}</h3>
        <p class="muted small task__pain">{{ t.pain || 'Проблема не описана' }}</p>
        <div class="card__foot">
          <span class="caps muted">{{ t.industry || '—' }}</span>
          <span class="caps">{{ t.status === 'draft' ? 'Продолжить →' : 'Открыть →' }}</span>
        </div>
      </NuxtLink>
    </TransitionGroup>
    <UiEmpty v-else title="Здесь пусто" text="Создайте задачу — AI поможет описать проблему и результат." icon="doc">
      <NuxtLink to="/entrepreneur/tasks/new" class="btn">Новая задача</NuxtLink>
    </UiEmpty>
  </div>
</template>

<style scoped>
.task {
  display: flex !important;
  flex-direction: column;
}

.task__pain {
  display: -webkit-box;
  margin: 4px 0 0;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.task .card__foot {
  margin-top: auto;
  padding-top: 18px;
}
</style>
