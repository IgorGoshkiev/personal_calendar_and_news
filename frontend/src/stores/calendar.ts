import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { CalendarDay } from '@/types/api'
import { api } from '@/api/client'

function todayISO(): string {
  return new Date().toISOString().slice(0, 10)
}

export const useCalendarStore = defineStore('calendar', () => {
  const selectedDate = ref<string>(todayISO())
  const day = ref<CalendarDay | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchDay(date: string) {
    selectedDate.value = date
    loading.value = true
    error.value = null
    try {
      day.value = await api.get<CalendarDay>(`/calendar/${date}`)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки'
      day.value = null
    } finally {
      loading.value = false
    }
  }

  return { selectedDate, day, loading, error, fetchDay }
})