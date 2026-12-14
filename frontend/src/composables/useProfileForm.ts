import { computed, ref, watch } from 'vue'
import { useUserStore } from '@/stores/user'

const INTEREST_SUGGESTIONS = [
  'tech', 'science', 'space', 'finance', 'business',
  'health', 'sport', 'art', 'music', 'travel',
  'ai', 'climate', 'crypto', 'education',
]

export function useProfileForm() {
  const store = useUserStore()

  const birthDate = ref('')
  const interests = ref<string[]>([])
  const newInterest = ref('')
  const localError = ref<string | null>(null)
  const saved = ref(false)

  // при загрузке профиля — заполняем форму
  watch(
    () => store.user,
    (u) => {
      if (u) {
        birthDate.value = u.birth_date
        interests.value = [...u.interests]
      }
    },
    { immediate: true },
  )

  const maxBirthDate = computed(() => new Date().toISOString().slice(0, 10))

  const canSave = computed(
    () => !!birthDate.value && birthDate.value <= maxBirthDate.value,
  )

  const dirty = computed(() => {
    const u = store.user
    if (!u) return false
    if (u.birth_date !== birthDate.value) return true
    if (u.interests.length !== interests.value.length) return true
    return u.interests.some((i, idx) => i !== interests.value[idx])
  })

  const willResetAdaptation = computed(() => {
    const u = store.user
    if (!u) return false
    const a = [...u.interests].sort().join(',')
    const b = [...interests.value].sort().join(',')
    return a !== b
  })

  function addInterest(raw: string) {
    const value = raw.trim().toLowerCase()
    if (!value) return
    if (value.length > 40) {
      localError.value = 'Интерес слишком длинный (макс. 40 символов)'
      return
    }
    if (interests.value.includes(value)) {
      localError.value = `«${value}» уже добавлен`
      return
    }
    if (interests.value.length >= 20) {
      localError.value = 'Максимум 20 интересов'
      return
    }
    interests.value.push(value)
    newInterest.value = ''
    localError.value = null
  }

  function removeInterest(value: string) {
    interests.value = interests.value.filter((i) => i !== value)
  }

  function addSuggestion(value: string) {
    if (!interests.value.includes(value)) addInterest(value)
  }

  async function save() {
    localError.value = null
    saved.value = false

    if (!birthDate.value) {
      localError.value = 'Укажите дату рождения'
      return
    }
    if (birthDate.value > maxBirthDate.value) {
      localError.value = 'Дата рождения не может быть в будущем'
      return
    }

    await store.updateProfile({
      birth_date: birthDate.value,
      interests: interests.value,
    })

    if (!store.error) {
      saved.value = true
      setTimeout(() => (saved.value = false), 2000)
    }
  }

  return {
    // состояние
    birthDate,
    interests,
    newInterest,
    localError,
    saved,
    // вычисляемые
    maxBirthDate,
    canSave,
    dirty,
    willResetAdaptation,
    // действия
    addInterest,
    removeInterest,
    addSuggestion,
    save,
    // из стора
    store,
    suggestions: INTEREST_SUGGESTIONS,
  }
}