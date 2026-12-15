<script setup lang="ts">
import TileGrid from '@/components/layout/TileGrid.vue'
import ProfileTile from '@/components/tiles/ProfileTile.vue'
import CalendarTile from '@/components/tiles/CalendarTile.vue'
import HabitsTile from '@/components/tiles/HabitsTile.vue'
import EntertainmentTile from '@/components/tiles/EntertainmentTile.vue'
import NewsTile from '@/components/tiles/NewsTile.vue'
</script>

<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-bold text-slate-800">Кабинет</h1>
    <TileGrid>
      <ProfileTile />
      <CalendarTile />
      <HabitsTile />
      <EntertainmentTile />
      <div class="lg:col-span-2">
        <NewsTile />
      </div>
    </TileGrid>
  </div>
</template>