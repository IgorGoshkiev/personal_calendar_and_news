<script setup lang="ts">
defineProps<{ id: string }>()
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-slate-800">История привычки</h1>
    <div class="rounded-2xl bg-surface p-6 shadow-sm">
      <p class="text-sm text-slate-500">
        Заглушка для привычки <code>{{ id }}</code>
      </p>
    </div>
  </div>
</template>