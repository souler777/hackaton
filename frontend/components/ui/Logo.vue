<script setup lang="ts">
/** «Ключ»: контурный ромб. В шапке слово выезжает, когда ромб прокручивается. */
withDefaults(defineProps<{ to?: string; pill?: boolean; dark?: boolean }>(), { to: '/' })
</script>

<template>
  <NuxtLink :to="to" class="logo" :class="{ 'logo--pill': pill, 'logo--dark': dark }" aria-label="Ключ — на главную">
    <span class="logo__mark" aria-hidden="true">
      <svg viewBox="0 0 32 32" fill="none">
        <rect
          x="6.6"
          y="6.6"
          width="18.8"
          height="18.8"
          rx="4.4"
          stroke="currentColor"
          stroke-width="3"
          stroke-linejoin="round"
          transform="rotate(45 16 16)"
        />
      </svg>
    </span>
    <span class="logo__reveal">
      <span class="logo__word">Ключ</span>
    </span>
  </NuxtLink>
</template>

<style scoped>
.logo {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--ink);
  white-space: nowrap;
}

.logo--pill {
  height: 46px;
  padding: 0 10px;
  gap: 0;
  border-radius: var(--pill);
  background: #fff;
  color: var(--ink);
  transition: padding 0.5s var(--ease);
}

.logo--pill:hover,
.logo--pill:focus-visible {
  padding: 0 16px 0 12px;
}

.logo--dark {
  height: 40px;
  padding: 0 18px 0 14px;
  border-radius: var(--pill);
  background: var(--dark);
  color: #fff;
}

.logo__mark {
  display: grid;
  flex: none;
  place-items: center;
  width: 34px;
  height: 34px;
  color: var(--accent);
  transition: transform 0.7s var(--ease);
}

.logo__mark svg {
  width: 34px;
  height: 34px;
}

.logo:hover .logo__mark,
.logo:focus-visible .logo__mark {
  transform: rotate(360deg);
}

.logo__reveal {
  display: grid;
  grid-template-columns: 1fr;
}

.logo__word {
  min-width: 0;
  overflow: hidden;
  text-transform: uppercase;
}

.logo--pill .logo__reveal {
  grid-template-columns: 0fr;
  margin-left: 0;
  transition:
    grid-template-columns 0.5s var(--ease),
    margin-left 0.5s var(--ease);
}

.logo--pill .logo__word {
  opacity: 0;
  transform: translateX(-10px);
  transition:
    opacity 0.35s ease,
    transform 0.5s var(--ease);
}

.logo--pill:hover .logo__reveal,
.logo--pill:focus-visible .logo__reveal {
  grid-template-columns: 1fr;
  margin-left: 10px;
}

.logo--pill:hover .logo__word,
.logo--pill:focus-visible .logo__word {
  opacity: 1;
  transform: translateX(0);
}

@media (prefers-reduced-motion: reduce) {
  .logo__mark,
  .logo--pill,
  .logo--pill .logo__reveal,
  .logo--pill .logo__word {
    transition: none;
  }

  .logo:hover .logo__mark,
  .logo:focus-visible .logo__mark {
    transform: none;
  }

  .logo--pill .logo__reveal {
    grid-template-columns: 1fr;
    margin-left: 10px;
  }

  .logo--pill .logo__word {
    opacity: 1;
    transform: none;
  }
}
</style>
