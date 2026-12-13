<script setup lang="ts">
/**
 * Voice input: press to record, press again to stop — the server turns speech into text (Whisper)
 * and the text is emitted to be added to the field. Hidden where the browser cannot record.
 */
const props = withDefaults(defineProps<{ dark?: boolean; max?: number }>(), { dark: false, max: 120 })
const emit = defineEmits<{ text: [value: string] }>()

const toast = useToast()
const supported = ref(false)
const state = ref<'idle' | 'rec' | 'busy'>('idle')
const seconds = ref(0)
let recorder: MediaRecorder | null = null
let chunks: Blob[] = []
let timer: ReturnType<typeof setInterval> | null = null
let stream: MediaStream | null = null

onMounted(() => {
  supported.value = typeof window !== 'undefined' && 'MediaRecorder' in window && !!navigator.mediaDevices?.getUserMedia
})
onBeforeUnmount(() => cleanup())

function pickMime() {
  for (const t of ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg']) {
    if (MediaRecorder.isTypeSupported?.(t)) return t
  }
  return ''
}

function cleanup() {
  if (timer) clearInterval(timer)
  timer = null
  stream?.getTracks().forEach((t) => t.stop())
  stream = null
}

async function start() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true })
  } catch {
    toast.error('Нет доступа к микрофону — разрешите его в настройках браузера')
    return
  }
  const mime = pickMime()
  recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined)
  chunks = []
  recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data)
  recorder.onstop = send
  recorder.start()
  state.value = 'rec'
  seconds.value = 0
  timer = setInterval(() => {
    seconds.value++
    if (seconds.value >= props.max) stop()
  }, 1000)
}

function stop() {
  if (recorder && recorder.state !== 'inactive') recorder.stop()
  cleanup()
}

async function send() {
  const type = recorder?.mimeType || 'audio/webm'
  const blob = new Blob(chunks, { type })
  if (blob.size < 1500) {
    state.value = 'idle'
    toast.info('Слишком коротко — скажите хотя бы пару слов')
    return
  }
  state.value = 'busy'
  const ext = type.includes('mp4') ? 'm4a' : type.includes('ogg') ? 'ogg' : 'webm'
  const form = new FormData()
  form.append('audio', blob, `voice.${ext}`)
  try {
    const { text } = await api<{ text: string }>('/ai/transcribe', { method: 'POST', body: form })
    emit('text', text)
  } catch (e) {
    toast.error(e)
  } finally {
    state.value = 'idle'
  }
}

function toggle() {
  if (state.value === 'rec') stop()
  else if (state.value === 'idle') start()
}
</script>

<template>
  <button
    v-if="supported"
    type="button"
    class="vb"
    :class="[`is-${state}`, { 'vb--dark': dark }]"
    :aria-label="state === 'rec' ? 'Остановить запись' : 'Надиктовать голосом'"
    :title="state === 'rec' ? 'Остановить и распознать' : 'Надиктовать голосом'"
    :disabled="state === 'busy'"
    @click="toggle"
  >
    <span v-if="state === 'busy'" class="vb__spin" />
    <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
      <rect v-if="state === 'rec'" x="7" y="7" width="10" height="10" rx="2" fill="currentColor" />
      <template v-else>
        <rect x="9" y="3" width="6" height="11" rx="3" />
        <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
      </template>
    </svg>
    <span v-if="state === 'rec'" class="vb__time">{{ seconds }}с</span>
    <span v-else-if="state === 'busy'" class="vb__time">распознаём…</span>
  </button>
</template>

<style scoped>
.vb {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex: none;
  min-width: 36px;
  height: 36px;
  padding: 0 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: #fff;
  color: var(--ink);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition:
    background-color 0.2s,
    color 0.2s;
}

.vb:hover {
  border-color: var(--accent);
  color: var(--accent);
}

.vb--dark {
  border-color: transparent;
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

.vb.is-rec {
  border-color: var(--danger);
  background: var(--danger);
  color: #fff;
  animation: vb-pulse 1.2s ease-in-out infinite;
}

.vb.is-busy {
  cursor: wait;
}

.vb__spin {
  width: 14px;
  height: 14px;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes vb-pulse {
  50% {
    box-shadow: 0 0 0 6px rgba(210, 52, 52, 0.18);
  }
}
</style>
