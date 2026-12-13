<script setup lang="ts">
withDefaults(
  defineProps<{
    name?: string
    size?: number
  }>(),
  { name: 'spark', size: 28 },
)
</script>

<template>
  <svg
    class="pixel-icon"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    aria-hidden="true"
  >
    <template v-if="name === 'key'">
      <path d="M2 4h11v4h4v4h4v5h-5v-3h-3v3H9v-5H2V4zm3 3v2h5V7H5z" />
    </template>
    <template v-else-if="name === 'doc'">
      <path d="M3 2h12l6 6v14H3V2zm4 5v2h6V7H7zm0 5v2h10v-2H7zm0 5v2h7v-2H7zM15 3v5h5z" />
    </template>
    <template v-else-if="name === 'arrow'">
      <path d="M3 10h11V5l8 7-8 7v-5H3v-4z" />
    </template>
    <template v-else-if="name === 'user'">
      <path d="M8 2h8v3h3v7h-3v3H8v-3H5V5h3V2zm0 15h8v2h4v4H4v-4h4v-2z" />
    </template>
    <template v-else-if="name === 'chart'">
      <path d="M2 20h20v2H2V20zm2-7h4v6H4v-6zm6-5h4v11h-4V8zm6-5h4v16h-4V3z" />
    </template>
    <template v-else-if="name === 'upload'">
      <path d="M10 3h4v3h3v3h3v3h-6v6h-4v-6H4V9h3V6h3V3zM3 20h18v3H3v-3z" />
    </template>
    <template v-else-if="name === 'check'">
      <path d="M2 11h5v5h4v4h4v-4h3v-4h4V4h-4v4h-3v4h-4v-4H7v-2H2v5z" />
    </template>
    <template v-else-if="name === 'grid'">
      <path d="M2 2h8v8H2V2zm12 0h8v8h-8V2zM2 14h8v8H2v-8zm12 0h8v8h-8v-8z" />
    </template>
    <template v-else>
      <path d="M10 1h4v6h-4zM10 17h4v6h-4zM1 10h6v4H1zM17 10h6v4h-6zM8 8h8v8H8z" />
    </template>
  </svg>
</template>
