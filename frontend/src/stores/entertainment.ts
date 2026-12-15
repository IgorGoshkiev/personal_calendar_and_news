import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { TarotDrawRead, DiceRollRead } from '@/types/api'
import { api } from '@/api/client'

export const useEntertainmentStore = defineStore('entertainment', () => {
  const tarot = ref<TarotDrawRead | null>(null)
  const tarotLoading = ref(false)
  const tarotError = ref<string | null>(null)

  const dice = ref<DiceRollRead | null>(null)
  const diceLoading = ref(false)
  const diceError = ref<string | null>(null)

  async function drawTarot(date: string, force = false) {
    tarotLoading.value = true
    tarotError.value = null
    try {
      const q = `?date=${date}${force ? '&force=true' : ''}`
      tarot.value = await api.post<TarotDrawRead>(`/entertainment/tarot${q}`)
    } catch (e) {
      tarotError.value = e instanceof Error ? e.message : 'Ошибка вытягивания карты'
    } finally {
      tarotLoading.value = false
    }
  }

  async function rollDice(sides = 6) {
    diceLoading.value = true
    diceError.value = null
    try {
      dice.value = await api.post<DiceRollRead>(`/entertainment/dice?sides=${sides}`)
    } catch (e) {
      diceError.value = e instanceof Error ? e.message : 'Ошибка броска'
    } finally {
      diceLoading.value = false
    }
  }

  return {
    tarot, tarotLoading, tarotError,
    dice, diceLoading, diceError,
    drawTarot, rollDice,
  }
})