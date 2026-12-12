<script setup lang="ts">
const { list, dismiss } = useToast()
const icon = { ok: 'check', error: 'close', info: 'spark' } as const
</script>

<template>
  <div class="toasts" role="status" aria-live="polite">
    <TransitionGroup name="toast">
      <button
        v-for="t in list"
        :key="t.id"
        type="button"
        class="toast"
        :class="`toast--${t.kind}`"
        @click="dismiss(t.id)"
      >
        <span class="toast__icon"><UiIcon :name="icon[t.kind]" :size="16" /></span>
        <span>{{ t.text }}</span>
      </button>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toasts {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 100;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 10px;
  max-width: min(420px, calc(100vw - 32px));
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 16px;
  border: 0;
  border-radius: 16px;
  background: var(--dark);
  color: var(--on-dark);
  box-shadow: var(--shadow-lg);
  font-size: 14px;
  font-weight: 600;
  line-height: 1.4;
  text-align: left;
  cursor: pointer;
  pointer-events: auto;
}

.toast__icon {
  display: grid;
  place-items: center;
  flex: none;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--accent);
  color: #fff;
}

.toast--ok .toast__icon {
  background: #23a35f;
}

.toast--error .toast__icon {
  background: var(--danger);
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.35s var(--ease),
    transform 0.35s var(--ease);
}

.toast-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.96);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(30px);
}

.toast-move {
  transition: transform 0.35s var(--ease);
}

@media (max-width: 600px) {
  .toasts {
    left: 16px;
    right: 16px;
    bottom: 16px;
    align-items: stretch;
  }
}
</style>
