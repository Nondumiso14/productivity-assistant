// ============================================================
// USER STORE — Pinia
// This is our global state manager.
// Think of it like a shared whiteboard that all components
// can read from and write to.
//
// Without Pinia — each component reads from localStorage separately.
// With Pinia — one central place holds all user data and
// every component that needs it just reads from the store.
// ============================================================

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {

  // ── State (the data we store) ─────────────────────────
  // ref() makes a value reactive — Vue watches it for changes
  const token = ref(localStorage.getItem('token') || '')
  const userId = ref(localStorage.getItem('user_id') || '')
  const isPremium = ref(localStorage.getItem('is_premium') === 'true')
  const cohort = ref(localStorage.getItem('cohort') || '')
  const preferences = ref(
    JSON.parse(localStorage.getItem('preferences') || '{}')
  )

  // ── Computed (values derived from state) ──────────────
  // computed() automatically recalculates when dependencies change
  const isLoggedIn = computed(() => !!token.value)
  const displayName = computed(() => userId.value || 'Student')

  // ── Actions (functions that change state) ─────────────

  // Called after successful login or register
  function setUser(data) {
    token.value = data.access_token
    userId.value = data.username
    isPremium.value = data.is_premium
    cohort.value = data.cohort || ''

    // Save to localStorage so data persists on refresh
    localStorage.setItem('token', data.access_token)
    localStorage.setItem('user_id', data.username)
    localStorage.setItem('is_premium', data.is_premium)
    localStorage.setItem('cohort', data.cohort || '')
  }

  // Updates a single preference and saves to localStorage
  function updatePreference(key, value) {
    preferences.value[key] = value
    localStorage.setItem('preferences', JSON.stringify(preferences.value))
  }

  // Clears everything — called on logout
  function logout() {
    token.value = ''
    userId.value = ''
    isPremium.value = false
    cohort.value = ''
    preferences.value = {}
    localStorage.clear()
  }

  return {
    // State
    token,
    userId,
    isPremium,
    cohort,
    preferences,
    // Computed
    isLoggedIn,
    displayName,
    // Actions
    setUser,
    updatePreference,
    logout
  }
})