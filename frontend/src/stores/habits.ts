import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { HabitRead, HabitCreate, HabitToggleResult, HabitUpdate } from '@/types/api'
import { api } from '@/api/client'

export const useHabitsStore = defineStore('habits', () => {
  const habits = ref<HabitRead[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchHabits(date?: string) {
    loading.value = true
    error.value = null
    try {
      const q = date ? `?date=${date}` : ''
      habits.value = await api.get<HabitRead[]>(`/habits${q}`)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки'
    } finally {
      loading.value = false
    }
  }

  async function createHabit(payload: HabitCreate) {
    const created = await api.post<HabitRead>('/habits', payload)
    habits.value.push(created)
    return created
  }

  async function toggleHabit(id: string, date: string): Promise<HabitToggleResult> {
    const result = await api.post<HabitToggleResult>(
      `/habits/${id}/toggle?date=${date}`,
    )
    const habit = habits.value.find((h) => h.id === id)
    if (habit) habit.done_on_date = result.done
    return result
  }

  async function updateHabit(id: string, payload: HabitUpdate) {
    const updated = await api.patch<HabitRead>(`/habits/${id}`, payload)
    const idx = habits.value.findIndex((h) => h.id === id)
    if (idx !== -1) habits.value[idx] = updated
    return updated
  }

  async function deleteHabit(id: string) {
    await api.delete(`/habits/${id}`)
    habits.value = habits.value.filter((h) => h.id !== id)
  }

  return {
    habits, loading, error,
    fetchHabits, createHabit, toggleHabit, updateHabit, deleteHabit,
  }
})