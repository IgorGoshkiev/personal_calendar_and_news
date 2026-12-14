<script setup lang="ts">
withDefaults(defineProps<{ size?: 'sm' | 'md' | 'lg'; label?: string }>(), {
  size: 'md',
  label: 'Загрузка…',
})
</script>

<template>
  <div class="flex flex-col items-center justify-center gap-2 py-8">
    <span
      class="animate-spin rounded-full border-2 border-brand border-t-transparent"
      :class="{
        'h-5 w-5': size === 'sm',
        'h-8 w-8': size === 'md',
        'h-12 w-12': size === 'lg',
      }"
    />
    <span class="text-sm text-slate-500">{{ label }}</span>
  </div>
</template>