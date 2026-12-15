import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { NewsResponse, FeedbackCreate, AdaptationResetResult } from '@/types/api'
import { api } from '@/api/client'

export const useNewsStore = defineStore('news', () => {
  const news = ref<NewsResponse | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // отдельно — состояние реакций, чтобы не блокировать всю плитку
  const reacting = ref<string | null>(null) // url статьи, на которую сейчас идёт запрос
  const feedbackError = ref<string | null>(null)

  // сброс адаптации
  const resetting = ref(false)

  async function fetchNews(q = '') {
    loading.value = true
    error.value = null
    try {
      const query = q ? `?q=${encodeURIComponent(q)}` : ''
      news.value = await api.get<NewsResponse>(`/news${query}`)
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ошибка загрузки новостей'
    } finally {
      loading.value = false
    }
  }

  async function sendFeedback(payload: FeedbackCreate) {
    reacting.value = payload.url
    feedbackError.value = null
    try {
      await api.post('/news/feedback', payload)
      // бэкенд инвалидирует кэш; перезапрашиваем подборку с новыми весами
      await fetchNews()
    } catch (e) {
      feedbackError.value = e instanceof Error ? e.message : 'Ошибка реакции'
    } finally {
      reacting.value = null
    }
  }

  async function resetAdaptation() {
    resetting.value = true
    feedbackError.value = null
    try {
      await api.post<AdaptationResetResult>('/profile/adaptation/reset')
      await fetchNews()
    } catch (e) {
      feedbackError.value = e instanceof Error ? e.message : 'Ошибка сброса адаптации'
    } finally {
      resetting.value = false
    }
  }

  return {
    news, loading, error,
    reacting, feedbackError, resetting,
    fetchNews, sendFeedback, resetAdaptation,
  }
})