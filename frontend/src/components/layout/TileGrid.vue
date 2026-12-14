<script setup lang="ts">
defineProps<{ columns?: 'news' | 'default' }>()
</script>

<template>
  <div
    class="grid gap-4 sm:gap-6"
    :class="columns === 'news'
      ? 'grid-cols-1 lg:grid-cols-3'
      : 'grid-cols-1 md:grid-cols-2 xl:grid-cols-3'"
  >
    <slot />
  </div>
</template>