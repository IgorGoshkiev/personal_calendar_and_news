<script setup lang="ts">
import TileGrid from '@/components/layout/TileGrid.vue'
import ProfileTile from '@/components/tiles/ProfileTile.vue'
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-slate-800">Кабинет</h1>
    <TileGrid>
      <ProfileTile />
      <div class="rounded-2xl bg-surface p-5 shadow-sm">
        <h2 class="font-semibold text-slate-800">Календарь</h2>
        <p class="mt-1 text-sm text-slate-500">Заглу.</p>
      </div>
      <div class="rounded-2xl bg-surface p-5 shadow-sm">
        <h2 class="font-semibold text-slate-800">Привычки</h2>
        <p class="mt-1 text-sm text-slate-500">Заглушка. </p>
      </div>
      <div class="rounded-2xl bg-surface p-5 shadow-sm">
        <h2 class="font-semibold text-slate-800">Развлечения</h2>
        <p class="mt-1 text-sm text-slate-500">Заглушка. </p>
      </div>
      <div class="rounded-2xl bg-surface p-5 shadow-sm lg:col-span-2">
        <h2 class="font-semibold text-slate-800">Новости</h2>
        <p class="mt-1 text-sm text-slate-500">Заглушка. </p>
      </div>
    </TileGrid>
  </div>
</template>