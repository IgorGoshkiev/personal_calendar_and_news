<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useProfileForm } from '@/composables/useProfileForm'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import LoadingSpinner from '@/components/ui/LoadingSpinner.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const {
  birthDate,
  interests,
  newInterest,
  localError,
  saved,
  maxBirthDate,
  canSave,
  dirty,
  willResetAdaptation,
  addInterest,
  removeInterest,
  addSuggestion,
  save,
  store,
  suggestions,
} = useProfileForm()

onMounted(() => {
  if (!store.user && !store.loading) store.fetchProfile()
})

function onSubmit() {
  addInterest(newInterest.value) // добавим, если пользователь забыл нажать Enter
  save()
}
</script>

<template>
  <div class="mx-auto max-w-2xl space-y-6">
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-bold text-slate-800">Профиль</h1>
      <RouterLink to="/" class="text-sm text-slate-500 hover:text-brand">
        ← Назад в кабинет
      </RouterLink>
    </div>

    <LoadingSpinner v-if="store.loading && !store.user" />

    <ErrorBanner
      v-else-if="store.error && !store.user"
      :message="store.error"
      retry-label="Повторить"
      @retry="store.fetchProfile()"
    />

    <form
      v-else
      class="space-y-6 rounded-2xl bg-surface p-6 shadow-sm"
      @submit.prevent="onSubmit"
    >
      <!-- Дата рождения -->
      <BaseInput
        v-model="birthDate"
        label="Дата рождения"
        type="date"
        :error="birthDate && birthDate > maxBirthDate
          ? 'Дата не может быть в будущем'
          : undefined"
      />
      <p v-if="store.user" class="-mt-3 text-xs text-slate-500">
        Возраст: {{ store.user.age }} · Знак зодиака: {{ store.user.zodiac }}
      </p>

      <!-- Интересы -->
      <div>
        <label class="mb-1 block text-sm font-medium text-slate-700">
          Интересы (влияют на подбор новостей)
        </label>

        <div class="mb-2 flex flex-wrap gap-1.5">
          <span
            v-for="i in interests"
            :key="i"
            class="inline-flex items-center gap-1 rounded-full bg-brand/10 px-2.5 py-1 text-xs font-medium text-brand"
          >
            {{ i }}
            <button
              type="button"
              class="text-brand/60 hover:text-brand"
              @click="removeInterest(i)"
            >
              ✕
            </button>
          </span>
          <span v-if="!interests.length" class="text-xs text-slate-400">
            Пока пусто — добавьте интересы ниже
          </span>
        </div>

        <div class="flex gap-2">
          <input
            v-model="newInterest"
            type="text"
            placeholder="Например: tech, science, space…"
            class="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-brand focus:ring-2 focus:ring-brand/20"
            @keydown.enter.prevent="addInterest(newInterest)"
          />
          <BaseButton variant="secondary" @click="addInterest(newInterest)">
            Добавить
          </BaseButton>
        </div>

        <!-- Подсказки -->
        <div class="mt-2 flex flex-wrap gap-1.5">
          <button
            v-for="s in suggestions"
            :key="s"
            type="button"
            class="rounded-full border border-slate-200 px-2.5 py-1 text-xs text-slate-600 transition hover:border-brand hover:text-brand disabled:opacity-40"
            :disabled="interests.includes(s)"
            @click="addSuggestion(s)"
          >
            + {{ s }}
          </button>
        </div>
      </div>

      <!-- Предупреждение о сбросе адаптации -->
      <div
        v-if="willResetAdaptation"
        class="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800"
      >
        Интересы изменились — веса адаптации новостей будут сброшены
        к начальным значениям.
      </div>

      <!-- Ошибки -->
      <ErrorBanner v-if="localError" :message="localError" />
      <ErrorBanner v-if="store.error" :message="store.error" />

      <!-- Кнопки -->
      <div class="flex items-center justify-between pt-2">
        <span v-if="saved" class="text-sm text-green-600">✓ Сохранено</span>
        <span v-else-if="!dirty" class="text-xs text-slate-400">
          Изменений нет
        </span>
        <BaseButton
          type="submit"
          :loading="store.loading"
          :disabled="!canSave || !dirty"
        >
          Сохранить
        </BaseButton>
      </div>
    </form>
  </div>
</template>