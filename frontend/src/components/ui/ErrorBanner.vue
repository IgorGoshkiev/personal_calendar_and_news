<script setup lang="ts">
defineProps<{ message: string; retryLabel?: string }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <div class="flex items-start gap-3 rounded-lg border border-red-200 bg-red-50 p-3">
    <span class="text-red-500">⚠️</span>
    <div class="flex-1">
      <p class="text-sm text-red-800">{{ message }}</p>
      <button
        v-if="retryLabel"
        class="mt-2 text-xs font-medium text-red-700 underline"
        @click="$emit('retry')"
      >
        {{ retryLabel }}
      </button>
    </div>
  </div>
</template>