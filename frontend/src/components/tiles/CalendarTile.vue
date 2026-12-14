<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { VueDatePicker } from '@vuepic/vue-datepicker'
import '@vuepic/vue-datepicker/dist/main.css'
import { useCalendarStore } from '@/stores/calendar'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'
import { ru } from 'date-fns/locale'

const store = useCalendarStore()
const pickerOpen = ref(false)
const draftDate = ref<Date | null>(null)

onMounted(() => {
  if (!store.day && !store.loading) store.fetchDay(store.selectedDate)
})

function openPicker() {
  console.log('openPicker called, current:', pickerOpen.value)
  draftDate.value = new Date(store.selectedDate + 'T00:00:00')
  pickerOpen.value = true
  console.log('pickerOpen after:', pickerOpen.value)
}

function applyDate() {
  if (!draftDate.value) return
  // локальная дата → YYYY-MM-DD без сдвига часового пояса
  const d = draftDate.value
  const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
  store.fetchDay(iso)
  pickerOpen.value = false
}

function goToday() {
  const iso = new Date().toISOString().slice(0, 10)
  store.fetchDay(iso)
}

function retry() {
  store.fetchDay(store.selectedDate)
}
</script>

<template>
  <section class="rounded-2xl bg-surface p-5 shadow-sm">
    <header class="mb-4 flex items-center justify-between gap-2">
      <div>
        <h2 class="font-semibold text-slate-800">Календарь</h2>
        <p class="text-xs text-slate-500">{{ store.selectedDate }}</p>
      </div>
      <div class="flex gap-1">
        <BaseButton variant="ghost" size="sm" @click="goToday">Сегодня</BaseButton>
        <BaseButton variant="secondary" size="sm" @click="openPicker">
          Выбрать
        </BaseButton>
      </div>
    </header>

    <LoadingSpinner v-if="store.loading" size="sm" />

    <ErrorBanner
      v-else-if="store.error"
      :message="store.error"
      retry-label="Повторить"
      @retry="retry"
    />

    <div v-else-if="store.day" class="space-y-4">
      <!-- Знак дня -->
      <div class="flex items-center gap-2 text-sm text-slate-600">
        <span class="rounded-full bg-brand/10 px-2.5 py-1 text-xs font-medium text-brand">
          {{ store.day.zodiac_of_day }}
        </span>
        <span class="text-xs text-slate-400">
          знак дня · ваш знак: {{ store.day.zodiac }}
        </span>
      </div>

      <!-- Установка -->
      <div class="rounded-xl bg-brand/5 p-3">
        <p class="text-xs font-medium uppercase tracking-wide text-brand/80">
          Установка дня
        </p>
        <p class="mt-1 text-sm text-slate-700">{{ store.day.setting }}</p>
      </div>

      <!-- Гороскоп -->
      <div>
        <p class="text-xs font-medium uppercase tracking-wide text-slate-400">
          Гороскоп
        </p>
        <p class="mt-1 text-sm text-slate-700">{{ store.day.horoscope }}</p>
      </div>

      <!-- Аркан дня -->
      <div class="flex items-center gap-2 text-sm">
        <span class="text-lg">🔮</span>
        <span class="text-slate-500">Аркан дня:</span>
        <span class="font-medium text-slate-700">{{ store.day.tarot_hint }}</span>
      </div>

      <p class="border-t border-slate-100 pt-3 text-xs text-slate-400">
        {{ store.day.disclaimer }}
      </p>
    </div>
  </section>

  <!-- Модалка выбора даты -->
  <BaseModal :open="pickerOpen" title="Выберите дату" @close="pickerOpen = false">
    <div class="space-y-4">
      <VueDatePicker
        v-model="draftDate"
        inline
        auto-apply
        :enable-time-picker="false"
        :locale="ru"
      />
      <div class="flex justify-end gap-2">
        <BaseButton variant="ghost" @click="pickerOpen = false">Отмена</BaseButton>
        <BaseButton :disabled="!draftDate" @click="applyDate">Применить</BaseButton>
      </div>
    </div>
  </BaseModal>
</template>