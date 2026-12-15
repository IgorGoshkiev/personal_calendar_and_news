<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useNewsStore } from '@/stores/news'
import BaseButton from '@/components/ui/BaseButton.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const store = useNewsStore()
const query = ref('')


onMounted(() => {
  if (!store.news && !store.loading) store.fetchNews()
})

function onSearch() {
  store.fetchNews(query.value.trim())
}

async function onFeedback(url: string, title: string, source: string, action: 'like' | 'dislike') {
  await store.sendFeedback({ url, title, source, action })
}

async function onReset() {
  await store.resetAdaptation()
}

function providerLabel(p: string): string {
  return { gnews: 'GNews', rss: 'RSS', sample: 'демо' }[p] ?? p
}

function formatDate(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  return d.toLocaleDateString('ru-RU', { day: '2-digit', month: 'short' })
}
</script>

<template>
  <section class="rounded-2xl bg-surface p-5 shadow-sm">
    <header class="mb-4 flex flex-wrap items-center justify-between gap-2">
      <h2 class="font-semibold text-slate-800">Новости</h2>
      <div class="flex items-center gap-2 text-xs">
        <template v-if="store.news">
          <span class="rounded-full bg-slate-100 px-2 py-0.5 text-slate-500">
            {{ providerLabel(store.news.provider) }}
          </span>
          <span
            v-if="store.news.from_cache"
            class="rounded-full bg-amber-100 px-2 py-0.5 text-amber-700"
            title="Данные из кэша (TTL 15 минут)"
          >
            кэш
          </span>
        </template>
      </div>
    </header>

    <!-- Поиск -->
    <div class="mb-4 flex gap-2">
      <input
        v-model="query"
        type="text"
        placeholder="Поисковый запрос (необязательно)…"
        class="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/20"
        @keydown.enter="onSearch"
      />
      <BaseButton size="sm" :loading="store.loading" @click="onSearch">
        Найти
      </BaseButton>
    </div>

    <LoadingSpinner v-if="store.loading && !store.news" />

    <ErrorBanner
      v-else-if="store.error && !store.news"
      :message="store.error"
      retry-label="Повторить"
      @retry="store.fetchNews()"
    />

    <div v-else-if="store.news" class="space-y-4">
        <!-- Индикатор весов адаптации -->
        <div class="flex flex-wrap items-center gap-2 rounded-xl bg-brand/5 p-3 text-xs">
        <span class="font-medium text-brand">Веса адаптации:</span>
        <span class="rounded bg-white px-2 py-0.5 text-slate-600">
            интересы ×{{ (store.news.adaptation_weights?.interest_match ?? 0).toFixed(2) }}
        </span>
        <span class="rounded bg-white px-2 py-0.5 text-slate-600">
            источник ×{{ (store.news.adaptation_weights?.source_bonus ?? 0).toFixed(2) }}
        </span>
        <span class="rounded bg-white px-2 py-0.5 text-slate-600">
            свежесть ×{{ (store.news.adaptation_weights?.recency ?? 0).toFixed(2) }}
        </span>
        <span class="rounded bg-white px-2 py-0.5 text-slate-600">
            штраф ×{{ (store.news.adaptation_weights?.penalty_dislike ?? 0).toFixed(2) }}
        </span>
        <button
            class="ml-auto rounded-lg border border-brand/30 px-2 py-1 text-brand transition hover:bg-brand/10 disabled:opacity-40"
            :disabled="store.resetting"
            @click="onReset"
        >
            {{ store.resetting ? 'Сбрасываем…' : 'Сбросить' }}
        </button>
        </div>
      <ErrorBanner v-if="store.feedbackError" :message="store.feedbackError" />

      <!-- Список статей -->
      <ul v-if="store.news.articles.length" class="space-y-3">
        <li
          v-for="a in store.news.articles"
          :key="a.url"
          class="rounded-xl border border-slate-100 p-3 transition hover:border-slate-200"
        >
          <div class="mb-1 flex items-center gap-2 text-xs text-slate-400">
            <span>{{ a.source }}</span>
            <span v-if="a.published_at">· {{ formatDate(a.published_at) }}</span>
            <span class="ml-auto rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[10px]">
              score {{ a.score.toFixed(2) }}
            </span>
          </div>

          <a
            :href="a.url"
            target="_blank"
            rel="noopener noreferrer"
            class="text-sm font-medium text-slate-800 hover:text-brand"
          >
            {{ a.title }}
          </a>

          <p v-if="a.description" class="mt-1 line-clamp-2 text-xs text-slate-500">
            {{ a.description }}
          </p>

          <!-- reasons -->
          <div v-if="a.reasons.length" class="mt-2 flex flex-wrap gap-1">
            <span
              v-for="(r, i) in a.reasons"
              :key="i"
              class="rounded-full bg-brand/10 px-2 py-0.5 text-[10px] text-brand"
            >
              {{ r }}
            </span>
          </div>

          <!-- like/dislike -->
          <div class="mt-2 flex items-center gap-2">
            <button
              class="flex items-center gap-1 rounded-lg border px-2 py-1 text-xs transition disabled:opacity-40"
              :class="'border-slate-200 text-slate-500 hover:border-green-400 hover:text-green-600'"
              :disabled="store.reacting === a.url"
              @click="onFeedback(a.url, a.title, a.source, 'like')"
            >
              👍 Интересно
            </button>
            <button
              class="flex items-center gap-1 rounded-lg border px-2 py-1 text-xs transition disabled:opacity-40"
              :class="'border-slate-200 text-slate-500 hover:border-red-400 hover:text-red-600'"
              :disabled="store.reacting === a.url"
              @click="onFeedback(a.url, a.title, a.source, 'dislike')"
            >
              👎 Не интересно
            </button>
            <span
              v-if="store.reacting === a.url"
              class="text-xs text-slate-400"
            >
              …
            </span>
          </div>
        </li>
      </ul>

      <p v-else class="text-sm text-slate-400">
        Новостей не найдено. Попробуйте другой запрос или сбросьте фильтр.
      </p>
    </div>

    <p class="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-400">
      Реальные новости из внешних источников. Подборка адаптируется под ваши
      интересы и реакции (👍/👎).
    </p>
  </section>
</template>