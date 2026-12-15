<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useHabitsStore } from '@/stores/habits'
import BaseButton from '@/components/ui/BaseButton.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const route = useRoute()
const habitsStore = useHabitsStore()

const habitId = computed(() => String(route.params.id))
const period = ref<7 | 30>(7)

// Локальная дата в YYYY-MM-DD (без UTC-сдвига)
function toISO(d: Date): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const dateTo = computed(() => toISO(new Date()))
const dateFrom = computed(() => {
  const d = new Date()
  d.setDate(d.getDate() - (period.value - 1))
  return toISO(d)
})

// список дней периода (по возрастанию)
const days = computed<string[]>(() => {
  const result: string[] = []
  const start = new Date(dateFrom.value + 'T00:00:00')
  for (let i = 0; i < period.value; i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    result.push(toISO(d))
  }
  return result
})

const habit = computed(() =>
  habitsStore.history.find((h) => h.id === habitId.value) ?? null,
)

// быстрый доступ: date -> done
const doneMap = computed<Record<string, boolean>>(() => {
  const map: Record<string, boolean> = {}
  for (const log of habit.value?.history ?? []) {
    map[log.date] = log.done
  }
  return map
})

const completedCount = computed(
  () => (habit.value?.history ?? []).filter((l) => l.done).length,
)

async function load() {
  await habitsStore.fetchHistory(dateFrom.value, dateTo.value)
}

onMounted(load)
watch([dateFrom, dateTo], load)

function setPeriod(p: 7 | 30) {
  period.value = p
}

function shortDay(iso: string): string {
  const d = new Date(iso + 'T00:00:00')
  return d.toLocaleDateString('ru-RU', { weekday: 'short' })
}

function dayNumber(iso: string): string {
  return iso.slice(8, 10)
}
</script>

<template>
  <div class="mx-auto max-w-4xl space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-slate-800">История привычки</h1>
        <p v-if="habit" class="text-sm text-slate-500">
          {{ habit.emoji || '•' }} {{ habit.title }}
        </p>
      </div>
      <RouterLink to="/" class="text-sm text-slate-500 hover:text-brand">
        ← Назад в кабинет
      </RouterLink>
    </div>

    <!-- Переключатель периода -->
    <div class="flex gap-2">
      <BaseButton
        :variant="period === 7 ? 'primary' : 'secondary'"
        size="sm"
        @click="setPeriod(7)"
      >
        7 дней
      </BaseButton>
      <BaseButton
        :variant="period === 30 ? 'primary' : 'secondary'"
        size="sm"
        @click="setPeriod(30)"
      >
        30 дней
      </BaseButton>
    </div>

    <LoadingSpinner v-if="habitsStore.historyLoading" />

    <ErrorBanner
      v-else-if="habitsStore.historyError"
      :message="habitsStore.historyError"
      retry-label="Повторить"
      @retry="load"
    />

    <div
      v-else-if="habit"
      class="space-y-4 rounded-2xl bg-surface p-6 shadow-sm"
    >
      <!-- Сводка -->
      <div class="flex items-center gap-4 text-sm">
        <span class="rounded-full bg-brand/10 px-3 py-1 font-medium text-brand">
          Выполнено: {{ completedCount }} из {{ period }}
        </span>
        <span class="text-slate-500">
          Период: {{ dateFrom }} — {{ dateTo }}
        </span>
      </div>

      <!-- Сетка дней -->
      <div
        class="grid gap-1.5"
        :style="{
          gridTemplateColumns: `repeat(${Math.min(period, 15)}, minmax(0, 1fr))`,
        }"
      >
        <div
          v-for="d in days"
          :key="d"
          class="flex flex-col items-center justify-center rounded-lg border p-1.5 text-center transition"
          :class="doneMap[d]
            ? 'border-brand bg-brand text-white'
            : 'border-slate-200 bg-surface text-slate-400'"
          :title="d"
        >
          <span class="text-[10px] uppercase opacity-80">{{ shortDay(d) }}</span>
          <span class="text-sm font-semibold">{{ dayNumber(d) }}</span>
        </div>
      </div>

      <!-- Легенда -->
      <div class="flex items-center gap-4 border-t border-slate-100 pt-3 text-xs text-slate-400">
        <span class="flex items-center gap-1.5">
          <span class="h-3 w-3 rounded bg-brand" /> выполнено
        </span>
        <span class="flex items-center gap-1.5">
          <span class="h-3 w-3 rounded border border-slate-300 bg-surface" /> нет отметки
        </span>
      </div>
    </div>

    <div
      v-else
      class="rounded-2xl bg-surface p-6 text-sm text-slate-500 shadow-sm"
    >
      Привычка не найдена. Возможно, она удалена.
      <RouterLink to="/" class="ml-1 text-brand hover:underline">
        Вернуться в кабинет
      </RouterLink>
    </div>
  </div>
</template>