<script setup lang="ts">
defineProps<{ home?: string }>()
const year = new Date().getFullYear()
</script>

<template>
  <footer class="container">
    <div class="foot">
      <UiLogo :to="home || '/'" dark />
      <p>AI-платформа для решения<br />бизнес-задач</p>
      <span>© {{ year }} / Краснодар</span>
    </div>
  </footer>
</template>

<style scoped>
.foot {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-top: 32px;
  padding: 20px 0 28px;
  border-top: 1px solid var(--line);
  color: var(--ink-2);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.foot p {
  margin: 0;
  line-height: 1.3;
}
</style>
