import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { NewsResponse, FeedbackCreate } from '@/types/api'
import { api } from '@/api/client'

export const useNewsStore = defineStore('news', () => {
  const news = ref<NewsResponse | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchNews(q = '') {
    loading.value = true
    error.value = null
    try {
      const query = q ? `?q=${encodeURIComponent(q)}` : ''
      news.value = await api.get<NewsResponse>(`/news${query}`)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки'
    } finally {
      loading.value = false
    }
  }

  async function sendFeedback(payload: FeedbackCreate) {
    await api.post('/news/feedback', payload)
    await fetchNews() // пересортированная подборка
  }

  return { news, loading, error, fetchNews, sendFeedback }
})