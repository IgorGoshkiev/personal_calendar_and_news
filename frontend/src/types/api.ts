// ==================== PROFILE ====================
export interface AdaptationWeights {
  interest_match: number
  source_bonus: number
  recency: number
  penalty_dislike: number
}

export interface UserRead {
  id: string
  birth_date: string        // YYYY-MM-DD
  interests: string[]
  age: number
  zodiac: string
  adaptation_weights: AdaptationWeights
  created_at: string
  updated_at: string
}

export interface UserUpdate {
  birth_date?: string
  interests?: string[]
}

// ==================== CALENDAR ====================
export interface CalendarDay {
  date: string
  zodiac: string
  zodiac_of_day: string
  setting: string
  horoscope: string
  tarot_hint: string
  disclaimer: string
}

// ==================== HABITS ====================
export interface HabitRead {
  id: string
  title: string
  emoji: string | null
  color: string | null
  archived: boolean
  created_at: string
  done_on_date: boolean
}

export interface HabitCreate {
  title: string
  emoji?: string
  color?: string
}

export interface HabitUpdate {
  title?: string
  emoji?: string
  color?: string
  archived?: boolean
}

export interface HabitToggleResult {
  habit_id: string
  date: string
  done: boolean
  created: boolean
}

export interface HabitLogRead {
  date: string
  done: boolean
}

export interface HabitWithHistory extends HabitRead {
  history: HabitLogRead[]
}

// ==================== ENTERTAINMENT ====================
export interface TarotCard {
  id: string
  name: string
  meaning_upright: string
  meaning_reversed: string
}

export interface TarotDrawRead {
  date: string
  card: TarotCard
  orientation: 'upright' | 'reversed'
  meaning: string
  reused: boolean
  disclaimer: string
}

export interface DiceRollRead {
  value: number
  sides: number
  disclaimer: string
}

// ==================== NEWS ====================
export interface NewsArticle {
  title: string
  description: string
  url: string
  source: string
  published_at: string | null
  score: number
  reasons: string[]
}

export interface NewsResponse {
  articles: NewsArticle[]
  provider: string
  from_cache: boolean
  total: number
  query: string
  adaptation_weights: AdaptationWeights
}

export interface FeedbackCreate {
  url: string
  title: string
  source?: string | null
  action: 'like' | 'dislike'
}

export interface FeedbackRead {
  id: string
  article_url: string
  action: string
  weights_after: AdaptationWeights
  created_at: string
}

// ==================== ADAPTATION ====================
export interface AdaptationState {
  weights: AdaptationWeights
  defaults: AdaptationWeights
  feedback_count: number
  last_feedback_at: string | null
  history: Array<{
    id: string
    article_url: string
    title: string
    action: string
    weights_after: AdaptationWeights
    created_at: string
  }>
}

export interface AdaptationResetResult {
  weights: AdaptationWeights
  message: string
}