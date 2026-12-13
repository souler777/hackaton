<script setup lang="ts">
definePageMeta({ layout: 'admin' })

const route = useRoute()
const id = computed(() => String(route.params.id))
const note = ref('')
const done = ref('')
const pending = ref(false)

async function decide(action: string) {
  pending.value = true
  done.value = ''
  try {
    const { api, getTokens } = useApi()
    if (getTokens().accessToken) {
      await api(`/admin/moderation/cases/${id.value}/decide`, {
        method: 'POST',
        body: { action, note: note.value || undefined },
      })
    }
    done.value = `Решение «${action}» зафиксировано${getTokens().accessToken ? '' : ' (локально, без API)'}`
  } catch (e: unknown) {
    done.value = e instanceof Error ? e.message : 'Ошибка'
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <div>
    <p class="eyebrow">CASE {{ id }}</p>
    <h1 class="display">Карточка модерации</h1>
    <p class="lead" style="margin-top: 12px">
      Контекст пилота, AI-саммари и ваши действия. Ключи и KPI-confirm здесь не трогаем.
    </p>

    <div class="panel" style="margin-top: 32px; max-width: 640px">
      <div class="field">
        <label>Заметка</label>
        <textarea v-model="note" rows="3" placeholder="Комментарий для аудита" />
      </div>
      <div class="row" style="margin-top: 8px">
        <button class="btn" type="button" :disabled="pending" @click="decide('approve')">
          Approve
        </button>
        <button class="btn btn--ghost" type="button" :disabled="pending" @click="decide('request_changes')">
          Вернуть
        </button>
        <button class="btn btn--ghost" type="button" :disabled="pending" @click="decide('reject')">
          Reject
        </button>
        <button class="btn btn--ghost" type="button" :disabled="pending" @click="decide('dismiss')">
          Dismiss chat
        </button>
      </div>
      <p v-if="done" class="badge badge--ok" style="margin-top: 16px">{{ done }}</p>
    </div>

    <NuxtLink class="btn btn--ghost" style="margin-top: 24px" to="/admin">← Назад</NuxtLink>
  </div>
</template>
