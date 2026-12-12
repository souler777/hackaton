<script setup lang="ts">
withDefaults(
  defineProps<{
    eyebrow?: string
    title?: string
    body?: string
    hints?: string[]
    tags?: string[]
    unrealistic?: boolean
  }>(),
  {
    eyebrow: 'AI / ПОДСКАЗКА',
    title: 'Подсказка',
    body: '',
    hints: () => [],
    tags: () => [],
  },
)
</script>

<template>
  <aside class="hint">
    <div class="hint__spark" aria-hidden="true">✦</div>
    <p class="hint__eye">{{ eyebrow }}</p>
    <h4 class="hint__title">{{ title }}</h4>
    <p v-if="unrealistic" class="badge badge--danger" style="margin-bottom: 12px">
      Вердикт: нереалистично
    </p>
    <p v-if="body" class="hint__body">{{ body }}</p>
    <ul v-if="hints?.length" class="hint__list">
      <li v-for="(h, i) in hints" :key="i">{{ h }}</li>
    </ul>
    <div v-if="tags?.length" class="hint__tags">
      <span v-for="t in tags" :key="t" class="hint__tag">{{ t }}</span>
    </div>
  </aside>
</template>

<style scoped>
.hint {
  border: 1px solid #333;
  background: #181818;
  padding: 27px;
  min-height: 430px;
}
.hint__spark {
  font-size: 20px;
  margin-bottom: 14px;
  color: #f5f5f2;
}
.hint__eye {
  margin: 0 0 20px;
  color: #92928f;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.14em;
}
.hint__title {
  margin: 0 0 18px;
  color: #f5f5f2;
  font-size: 25px;
  font-weight: 600;
  line-height: 1.15;
  letter-spacing: -0.02em;
}
.hint__body,
.hint__list {
  margin: 0;
  color: #a3a3a0;
  font-size: 12px;
  line-height: 1.6;
}
.hint__list {
  padding-left: 16px;
}
.hint__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 28px;
}
.hint__tag {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 24px;
  padding: 0 12px;
  border: 1px solid #555;
  border-radius: 99px;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.04em;
}
</style>
