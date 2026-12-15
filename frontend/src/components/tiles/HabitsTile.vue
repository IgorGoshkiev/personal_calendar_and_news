<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { useHabitsStore } from '@/stores/habits'
import { useCalendarStore } from '@/stores/calendar'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const EMOJI_OPTIONS = ['🙂', '💧', '🏃', '📚', '🧘', '🍎', '😴', '💪']

const habitsStore = useHabitsStore()
const calendarStore = useCalendarStore()

const newTitle = ref('')
const newEmoji = ref('')
const creating = ref(false)
const showEmojiPicker = ref(false)

onMounted(() => {
  if (!habitsStore.habits.length && !habitsStore.loading) {
    habitsStore.fetchHabits(calendarStore.selectedDate)
  }
})

watch(
  () => calendarStore.selectedDate,
  (date) => {
    habitsStore.fetchHabits(date)
  },
)

function pickEmoji(e: string) {
  newEmoji.value = e
  showEmojiPicker.value = false
}

async function onCreate() {
  const title = newTitle.value.trim()
  if (!title) return
  creating.value = true
  try {
    await habitsStore.createHabit({
      title,
      emoji: newEmoji.value.trim() || undefined,
    })
    newTitle.value = ''
    newEmoji.value = ''
    await habitsStore.fetchHabits(calendarStore.selectedDate)
  } catch (e) {
    habitsStore.error = e instanceof Error ? e.message : 'Ошибка создания'
  } finally {
    creating.value = false
  }
}

async function onToggle(id: string) {
  try {
    await habitsStore.toggleHabit(id, calendarStore.selectedDate)
  } catch (e) {
    habitsStore.error = e instanceof Error ? e.message : 'Ошибка отметки'
  }
}
</script>

<template>
  <section class="rounded-2xl bg-surface p-5 shadow-sm">
    <header class="mb-4 flex items-center justify-between">
      <div>
        <h2 class="font-semibold text-slate-800">Привычки</h2>
        <p class="text-xs text-slate-500">{{ calendarStore.selectedDate }}</p>
      </div>
      <span class="text-xs text-slate-400">
        {{ habitsStore.habits.filter(h => h.done_on_date).length }} / {{ habitsStore.habits.length }}
      </span>
    </header>

        <!-- Создание -->
    <div class="relative mb-4">
    <div class="flex items-end gap-2">
        <!-- Эмодзи: компактное поле + кнопка пикера -->
        <div class="relative">
        <input
            v-model="newEmoji"
            type="text"
            maxlength="2"
            placeholder="🙂"
            class="h-9 w-9 rounded-lg border border-slate-300 bg-surface text-center text-base outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20"
        />
        <button
            type="button"
            class="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-brand text-[9px] leading-none text-white shadow"
            title="Выбрать эмодзи"
            @click="showEmojiPicker = !showEmojiPicker"
        >
            ▾
        </button>
        </div>

        <div class="flex-1">
        <BaseInput
            v-model="newTitle"
            placeholder="Новая привычка…"
            @enter="onCreate"
        />
        </div>

        <BaseButton size="sm" :loading="creating" @click="onCreate">
        +
        </BaseButton>
    </div>

    <!-- Эмодзи-пикер -->
    <div
        v-if="showEmojiPicker"
        class="absolute left-0 top-full z-10 mt-1 flex flex-wrap gap-1 rounded-xl border border-slate-200 bg-surface p-2 shadow-lg"
    >
        <button
        v-for="e in EMOJI_OPTIONS"
        :key="e"
        type="button"
        class="flex h-8 w-8 items-center justify-center rounded-lg text-base transition hover:bg-slate-100"
        :class="newEmoji === e && 'bg-brand/10'"
        @click="pickEmoji(e)"
        >
        {{ e }}
        </button>
    </div>
    </div>

    <LoadingSpinner v-if="habitsStore.loading && !habitsStore.habits.length" size="sm" />

    <ErrorBanner
      v-else-if="habitsStore.error && !habitsStore.habits.length"
      :message="habitsStore.error"
      retry-label="Повторить"
      @retry="habitsStore.fetchHabits(calendarStore.selectedDate)"
    />

    <ul v-else-if="habitsStore.habits.length" class="space-y-2">
      <li
        v-for="h in habitsStore.habits"
        :key="h.id"
        class="flex items-center gap-3 rounded-lg border border-slate-100 p-2 transition hover:border-slate-200"
      >
        <button
          class="flex h-6 w-6 shrink-0 items-center justify-center rounded-md border-2 transition"
          :class="h.done_on_date
            ? 'border-brand bg-brand text-white'
            : 'border-slate-300 hover:border-brand'"
          :title="h.done_on_date ? 'Снять отметку' : 'Отметить выполненной'"
          @click="onToggle(h.id)"
        >
          <span v-if="h.done_on_date" class="text-xs">✓</span>
        </button>

        <span class="text-lg">{{ h.emoji || '•' }}</span>
        <span
          class="flex-1 truncate text-sm"
          :class="h.done_on_date ? 'text-slate-400 line-through' : 'text-slate-700'"
        >
          {{ h.title }}
        </span>

        <RouterLink
          :to="`/habits/${h.id}/history`"
          class="text-xs text-slate-400 hover:text-brand"
          title="История"
        >
          📈
        </RouterLink>
      </li>
    </ul>

    <p v-else class="text-sm text-slate-400">
      Привычек пока нет — добавьте первую выше.
    </p>
  </section>
</template>