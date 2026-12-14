<script setup lang="ts">
import { RouterLink, useRoute } from 'vue-router'
import { computed } from 'vue'

const route = useRoute()
const isDashboard = computed(() => route.name === 'dashboard')
const isProfile = computed(() => route.name === 'profile')
</script>

<template>
  <header class="border-b border-slate-200 bg-surface">
    <div class="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
      <RouterLink to="/" class="flex items-center gap-2">
        <span class="text-xl">🗓️</span>
        <span class="text-lg font-semibold text-slate-800">Личный кабинет</span>
      </RouterLink>

      <nav class="flex items-center gap-1 text-sm">
        <RouterLink
          to="/"
          class="rounded-lg px-3 py-2 transition"
          :class="isDashboard
            ? 'bg-brand text-white'
            : 'text-slate-600 hover:bg-slate-100'"
        >
          Кабинет
        </RouterLink>
        <RouterLink
          to="/profile"
          class="rounded-lg px-3 py-2 transition"
          :class="isProfile
            ? 'bg-brand text-white'
            : 'text-slate-600 hover:bg-slate-100'"
        >
          Профиль
        </RouterLink>
      </nav>
    </div>
  </header>
</template>