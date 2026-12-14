<script setup lang="ts">
import { onMounted, computed } from 'vue'
import { RouterLink } from 'vue-router'
import { useUserStore } from '@/stores/user'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const store = useUserStore()

onMounted(() => {
  if (!store.user && !store.loading) store.fetchProfile()
})

const interestPreview = computed(() => {
  const list = store.user?.interests ?? []
  return list.slice(0, 5)
})
const hiddenCount = computed(() => {
  const list = store.user?.interests ?? []
  return Math.max(0, list.length - 5)
})
</script>

<template>
  <section class="rounded-2xl bg-surface p-5 shadow-sm">
    <header class="mb-4 flex items-center justify-between">
      <h2 class="font-semibold text-slate-800">Профиль</h2>
      <RouterLink
        to="/profile"
        class="text-sm font-medium text-brand hover:text-brand-light"
      >
        Настроить →
      </RouterLink>
    </header>

    <LoadingSpinner v-if="store.loading && !store.user" size="sm" />

    <ErrorBanner
      v-else-if="store.error && !store.user"
      :message="store.error"
      retry-label="Повторить"
      @retry="store.fetchProfile()"
    />

    <div v-else-if="store.user" class="space-y-3">
      <div class="flex items-center gap-4">
        <div
          class="flex h-14 w-14 items-center justify-center rounded-full bg-brand/10 text-2xl"
        >
          🧑
        </div>
        <div>
          <p class="text-2xl font-bold text-slate-800">{{ store.user.age }} лет</p>
          <p class="text-sm text-slate-500">
            {{ store.user.zodiac }} · {{ store.user.birth_date }}
          </p>
        </div>
      </div>

      <div v-if="store.user.interests.length" class="flex flex-wrap gap-1.5">
        <span
          v-for="i in interestPreview"
          :key="i"
          class="rounded-full bg-brand/10 px-2.5 py-1 text-xs font-medium text-brand"
        >
          {{ i }}
        </span>
        <span
          v-if="hiddenCount > 0"
          class="rounded-full bg-slate-100 px-2.5 py-1 text-xs text-slate-500"
        >
          +{{ hiddenCount }}
        </span>
      </div>
      <p v-else class="text-sm text-slate-400">
        Интересы не указаны — новости подбираются без персонализации.
      </p>
    </div>

    <p v-else class="text-sm text-slate-400">Профиль не загружен</p>
  </section>
</template>