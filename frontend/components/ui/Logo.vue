<script setup lang="ts">
/** «Ключ» mark: four blue diamonds forming one, as in the Figma file. `pill` wraps it in a white capsule. */
withDefaults(defineProps<{ to?: string; pill?: boolean; dark?: boolean }>(), { to: '/' })
</script>

<template>
  <NuxtLink :to="to" class="logo" :class="{ 'logo--pill': pill, 'logo--dark': dark }" aria-label="Ключ — на главную">
    <span class="logo__mark" aria-hidden="true"><i /><i /><i /><i /></span>
    <span class="logo__word">ключ</span>
  </NuxtLink>
</template>

<style scoped>
.logo {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--ink);
  white-space: nowrap;
}

.logo--pill {
  height: 46px;
  padding: 0 22px 0 16px;
  border-radius: var(--pill);
  background: #fff;
  color: var(--ink);
}

.logo--dark {
  height: 40px;
  padding: 0 18px 0 14px;
  border-radius: var(--pill);
  background: var(--dark);
  color: #fff;
}

.logo__mark {
  position: relative;
  width: 22px;
  height: 22px;
  transition: transform 0.6s var(--ease);
}

.logo__mark i {
  position: absolute;
  width: 8px;
  height: 8px;
  border-radius: 1px;
  background: var(--accent);
  transform: rotate(45deg);
  transition: transform 0.5s var(--ease);
}

.logo__mark i:nth-child(1) { left: 7px; top: 1px; }
.logo__mark i:nth-child(2) { left: 1px; top: 7px; }
.logo__mark i:nth-child(3) { left: 13px; top: 7px; }
.logo__mark i:nth-child(4) { left: 7px; top: 13px; }

.logo:hover .logo__mark {
  transform: rotate(90deg);
}

.logo:hover .logo__mark i:nth-child(1) { transform: rotate(45deg) translate(-1px, -1px); }
.logo:hover .logo__mark i:nth-child(4) { transform: rotate(45deg) translate(1px, 1px); }
</style>
