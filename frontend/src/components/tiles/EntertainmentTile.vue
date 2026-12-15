<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useEntertainmentStore } from '@/stores/entertainment'
import { useCalendarStore } from '@/stores/calendar'
import BaseButton from '@/components/ui/BaseButton.vue'
import ErrorBanner from '@/components/ui/ErrorBanner.vue'

const store = useEntertainmentStore()
const calendarStore = useCalendarStore()

const flipping = ref(false)
const shaking = ref(false)

// при смене даты — сбрасываем показанную карту (на новую дату ещё не тянули)
watch(
  () => calendarStore.selectedDate,
  () => {
    store.tarot = null
    store.tarotError = null
  },
)

const orientationLabel = computed(() =>
  store.tarot?.orientation === 'reversed' ? 'перевёрнутая' : 'прямая',
)

async function onDraw(force = false) {
  if (store.tarotLoading) return
  flipping.value = true
  await store.drawTarot(calendarStore.selectedDate, force)
  // небольшая задержка, чтобы анимация переворота успела проиграться
  setTimeout(() => (flipping.value = false), 450)
}

async function onRoll() {
  if (store.diceLoading) return
  shaking.value = true
  await store.rollDice(6)
  setTimeout(() => (shaking.value = false), 500)
}
</script>

<template>
  <section class="rounded-2xl bg-surface p-5 shadow-sm">
    <h2 class="mb-4 font-semibold text-slate-800">Развлечения</h2>

    <div class="grid gap-5 sm:grid-cols-2">
      <!-- ==================== ТАРО ==================== -->
      <div>
        <h3 class="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">
          Карта Таро · {{ calendarStore.selectedDate }}
        </h3>

        <!-- Карта / результат -->
        <div class="mb-3 flex min-h-[140px] items-center justify-center rounded-xl bg-brand/5 p-3">
          <!-- пусто -->
          <div
            v-if="!store.tarot && !store.tarotLoading"
            class="text-center text-sm text-slate-400"
          >
            <div class="mb-1 text-3xl">🃏</div>
            Нажмите «Вытянуть карту»
          </div>

          <!-- загрузка -->
          <div
            v-else-if="store.tarotLoading"
            class="flex flex-col items-center gap-2 text-sm text-slate-500"
          >
            <span class="h-8 w-8 animate-spin rounded-full border-2 border-brand border-t-transparent" />
            Тянем карту…
          </div>

          <!-- результат с переворотом -->
          <div
            v-else-if="store.tarot"
            class="tarot-card"
            :class="{ 'is-flipping': flipping }"
          >
            <div class="tarot-card__inner">
              <div class="tarot-card__front">
                <span class="text-4xl">🃏</span>
              </div>
              <div
                class="tarot-card__back"
                :class="store.tarot.orientation === 'reversed' && 'rotate-180'"
              >
                <p class="text-sm font-bold text-brand">{{ store.tarot.card.name }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Описание карты -->
        <div v-if="store.tarot" class="mb-3 space-y-1 text-center">
          <p class="text-sm font-semibold text-slate-800">
            {{ store.tarot.card.name }}
            <span class="font-normal text-slate-500">({{ orientationLabel }})</span>
          </p>
          <p class="text-xs text-slate-600">{{ store.tarot.meaning }}</p>
          <p v-if="store.tarot.reused" class="text-[11px] text-slate-400">
            Эта карта уже вытянута на {{ store.tarot.date }} — показана повторно.
          </p>
        </div>

        <ErrorBanner v-if="store.tarotError" :message="store.tarotError" />

        <div class="mt-2 flex gap-2">
          <BaseButton
            size="sm"
            :loading="store.tarotLoading"
            :disabled="flipping"
            @click="onDraw(false)"
          >
            {{ store.tarot ? 'Показать карту' : 'Вытянуть карту' }}
          </BaseButton>
          <BaseButton
            v-if="store.tarot"
            variant="secondary"
            size="sm"
            :disabled="flipping || store.tarotLoading"
            @click="onDraw(true)"
          >
            Перевытянуть
          </BaseButton>
        </div>
      </div>

      <!-- ==================== КУБИК ==================== -->
      <div>
        <h3 class="mb-2 text-xs font-medium uppercase tracking-wide text-slate-400">
          Кубик
        </h3>

        <div class="mb-3 flex min-h-[140px] items-center justify-center rounded-xl bg-brand/5 p-3">
          <div
            v-if="!store.dice && !store.diceLoading"
            class="text-center text-sm text-slate-400"
          >
            <div class="mb-1 text-3xl">🎲</div>
            Нажмите «Бросить кубик»
          </div>

          <div
            v-else-if="store.diceLoading"
            class="flex flex-col items-center gap-2 text-sm text-slate-500"
          >
            <span class="h-8 w-8 animate-spin rounded-full border-2 border-brand border-t-transparent" />
            Бросаем…
          </div>

          <div
            v-else-if="store.dice"
            class="flex h-16 w-16 items-center justify-center rounded-2xl bg-white text-3xl font-bold text-brand shadow-lg"
            :class="{ 'dice-shake': shaking }"
          >
            {{ store.dice.value }}
          </div>
        </div>

        <p v-if="store.dice" class="mb-3 text-center text-xs text-slate-500">
          Выпало {{ store.dice.value }} из {{ store.dice.sides }}
        </p>

        <ErrorBanner v-if="store.diceError" :message="store.diceError" />

        <div class="mt-2">
          <BaseButton
            size="sm"
            :loading="store.diceLoading"
            @click="onRoll"
          >
            Бросить кубик
          </BaseButton>
        </div>
      </div>
    </div>

    <p class="mt-4 border-t border-slate-100 pt-3 text-xs text-slate-400">
      Развлекательный контент. Не является предсказанием.
    </p>
  </section>
</template>

<style scoped>
/* ========== Переворот карты Таро ========== */
.tarot-card {
  width: 90px;
  height: 130px;
  perspective: 800px;
}

.tarot-card__inner {
  position: relative;
  width: 100%;
  height: 100%;
  transition: transform 0.45s ease;
  transform-style: preserve-3d;
  transform: rotateY(180deg); /* показываем обратную сторону по умолчанию */
}

.tarot-card.is-flipping .tarot-card__inner {
  transform: rotateY(0deg);
}

.tarot-card__front,
.tarot-card__back {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 0.75rem;
  backface-visibility: hidden;
  padding: 0.5rem;
  text-align: center;
}

.tarot-card__front {
  background: linear-gradient(135deg, #ede9fe, #ddd6fe);
}

.tarot-card__back {
  background: #ffffff;
  border: 2px solid #7c3aed;
  transform: rotateY(180deg);
}

/* ========== Тряска кубика ========== */
.dice-shake {
  animation: dice-shake 0.5s ease;
}

@keyframes dice-shake {
  0%   { transform: rotate(0deg) scale(1); }
  20%  { transform: rotate(-12deg) scale(1.1); }
  40%  { transform: rotate(12deg) scale(1.1); }
  60%  { transform: rotate(-8deg) scale(1.05); }
  80%  { transform: rotate(8deg) scale(1.05); }
  100% { transform: rotate(0deg) scale(1); }
}
</style>