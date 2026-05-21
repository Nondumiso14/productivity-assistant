// ============================================================
// USER STORE
// Global state for user data, chats and goals.
// ============================================================

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {

  // ── Auth state ──────────────────────────────────────────
  const token = ref(localStorage.getItem('token') || '')
  const userId = ref(localStorage.getItem('user_id') || '')
  const isPremium = ref(localStorage.getItem('is_premium') === 'true')
  const cohort = ref(localStorage.getItem('cohort') || '')
  const preferences = ref(JSON.parse(localStorage.getItem('preferences') || '{}'))

  // ── Chat state ───────────────────────────────────────────
  const chats = ref([])
  const currentChatId = ref(null)

  // ── Goals state ──────────────────────────────────────────
  const goals = ref([])

  // ── Computed ─────────────────────────────────────────────
  const isLoggedIn = computed(() => !!token.value)
  const displayName = computed(() => userId.value || 'Student')
  const activeGoals = computed(() => goals.value.filter(g => !g.is_completed))
  const completedGoals = computed(() => goals.value.filter(g => g.is_completed))

  // Group chats by date
  const groupedChats = computed(() => {
    const now = new Date()
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
    const yesterday = new Date(today)
    yesterday.setDate(yesterday.getDate() - 1)
    const lastWeek = new Date(today)
    lastWeek.setDate(lastWeek.getDate() - 7)

    const groups = { today: [], yesterday: [], lastWeek: [], older: [] }

    chats.value.forEach(chat => {
      const chatDate = new Date(chat.updated_at)
      const chatDay = new Date(chatDate.getFullYear(), chatDate.getMonth(), chatDate.getDate())

      if (chatDay >= today) {
        groups.today.push(chat)
      } else if (chatDay >= yesterday) {
        groups.yesterday.push(chat)
      } else if (chatDay >= lastWeek) {
        groups.lastWeek.push(chat)
      } else {
        groups.older.push(chat)
      }
    })

    return groups
  })

  // ── Actions ───────────────────────────────────────────────

  function setUser(data) {
    token.value = data.access_token
    userId.value = data.username
    isPremium.value = data.is_premium
    cohort.value = data.cohort || ''
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user_id', data.username)
    localStorage.setItem('is_premium', data.is_premium)
    localStorage.setItem('cohort', data.cohort || '')
  }

  function setChats(newChats) {
    chats.value = newChats
  }

  function addChat(chat) {
    chats.value.unshift(chat)
  }

  function setCurrentChat(chatId) {
    currentChatId.value = chatId
  }

  function removeChat(chatId) {
    chats.value = chats.value.filter(c => c.id !== chatId)
    if (currentChatId.value === chatId) {
      currentChatId.value = null
    }
  }

  function setGoals(newGoals) {
    goals.value = newGoals
  }

  function addGoalToStore(goal) {
    goals.value.push(goal)
  }

  function markGoalComplete(goalId) {
    const goal = goals.value.find(g => g.id === goalId)
    if (goal) goal.is_completed = true
  }

  function removeGoal(goalId) {
    goals.value = goals.value.filter(g => g.id !== goalId)
  }

  function updatePreference(key, value) {
    preferences.value[key] = value
    localStorage.setItem('preferences', JSON.stringify(preferences.value))
  }

  function logout() {
    token.value = ''
    userId.value = ''
    isPremium.value = false
    cohort.value = ''
    preferences.value = {}
    chats.value = []
    goals.value = []
    currentChatId.value = null
    localStorage.clear()
  }

  return {
    token, userId, isPremium, cohort, preferences,
    chats, currentChatId, goals,
    isLoggedIn, displayName, activeGoals, completedGoals, groupedChats,
    setUser, setChats, addChat, setCurrentChat, removeChat,
    setGoals, addGoalToStore, markGoalComplete, removeGoal,
    updatePreference, logout
  }
})