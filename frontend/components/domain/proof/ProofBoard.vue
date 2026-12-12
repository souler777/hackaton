<script setup lang="ts">
const store = useDeveloperStore()
const kind = ref<'project' | 'certificate' | 'repo'>('project')
const title = ref('')
const url = ref('')
const note = ref('')

const kindLabel: Record<string, string> = {
  project: 'Проект',
  certificate: 'Сертификат',
  repo: 'Репозиторий',
}

function add() {
  const next = title.value.trim()
  if (!next) return
  store.addProof({
    kind: kind.value,
    title: next,
    url: url.value.trim() || undefined,
    note: note.value.trim() || undefined,
  })
  title.value = ''
  url.value = ''
  note.value = ''
}
</script>

<template>
  <section class="dev-card">
    <p class="dev-kicker">Доказательства</p>
    <h2>Проекты, сертификаты, репозитории</h2>
    <ul class="dev-list">
      <li v-for="proof in store.myProofs" :key="proof.id" class="dev-row">
        <div>
          <strong>{{ proof.title }}</strong>
          <p class="dev-muted">{{ kindLabel[proof.kind] }}<template v-if="proof.note"> · {{ proof.note }}</template></p>
          <a v-if="proof.url" :href="proof.url" target="_blank" rel="noreferrer">{{ proof.url }}</a>
        </div>
        <button class="dev-btn" type="button" @click="store.removeProof(proof.id)">Убрать</button>
      </li>
      <li v-if="!store.myProofs.length" class="dev-muted">Доказательств пока нет — добавьте проект или репозиторий.</li>
    </ul>
    <form class="dev-form" @submit.prevent="add">
      <select v-model="kind" class="dev-select">
        <option value="project">Проект</option>
        <option value="certificate">Сертификат</option>
        <option value="repo">Репозиторий</option>
      </select>
      <input v-model="title" class="dev-input" placeholder="Название" required>
      <input v-model="url" class="dev-input" placeholder="Ссылка, если есть">
      <button class="dev-btn dev-btn--solid" type="submit">Добавить</button>
    </form>
    <input v-model="note" class="dev-input" placeholder="Короткая пометка" style="margin-top: 8px; width: 100%">
  </section>
</template>
