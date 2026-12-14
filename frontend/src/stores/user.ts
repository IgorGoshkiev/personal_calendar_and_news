import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { UserRead, UserUpdate } from '@/types/api'
import { api } from '@/api/client'

export const useUserStore = defineStore('user', () => {
  const user = ref<UserRead | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchProfile() {
    loading.value = true
    error.value = null
    try {
      user.value = await api.get<UserRead>('/profile')
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки'
    } finally {
      loading.value = false
    }
  }

  async function updateProfile(payload: UserUpdate) {
    loading.value = true
    error.value = null
    try {
      user.value = await api.put<UserRead>('/profile', payload)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка сохранения'
    } finally {
      loading.value = false
    }
  }

  return { user, loading, error, fetchProfile, updateProfile }
})