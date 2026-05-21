// ============================================================
// API SERVICE
// All backend communication in one place.
// Now includes chat history and learning goals.
// ============================================================

const API_URL = 'http://127.0.0.1:8000'

// ── Auth ─────────────────────────────────────────────────

export async function register(username, password, cohort, isPremium = false) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password, cohort, is_premium: isPremium })
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Registration failed')
  return data
}

export async function login(username, password) {
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Login failed')
  return data
}

// ── Chat ─────────────────────────────────────────────────

export async function sendMessage(message, token, chatId = null) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ message, chat_id: chatId })
  })
  if (response.status === 401) throw new Error('SESSION_EXPIRED')
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Chat failed')
  return data
}

export async function getChats(token) {
  const response = await fetch(`${API_URL}/chats`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await response.json()
  if (!response.ok) throw new Error('Failed to load chats')
  return data
}

export async function getChatMessages(chatId, token) {
  const response = await fetch(`${API_URL}/chats/${chatId}/messages`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await response.json()
  if (!response.ok) throw new Error('Failed to load messages')
  return data
}

export async function deleteChat(chatId, token) {
  const response = await fetch(`${API_URL}/chats/${chatId}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token}` }
  })
  if (!response.ok) throw new Error('Failed to delete chat')
  return await response.json()
}

// ── Goals ─────────────────────────────────────────────────

export async function getGoals(token) {
  const response = await fetch(`${API_URL}/goals`, {
    headers: { 'Authorization': `Bearer ${token}` }
  })
  const data = await response.json()
  if (!response.ok) throw new Error('Failed to load goals')
  return data
}

export async function addGoal(goal, category, token) {
  const response = await fetch(`${API_URL}/goals`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ goal, category })
  })
  const data = await response.json()
  if (!response.ok) throw new Error('Failed to add goal')
  return data
}

export async function completeGoal(goalId, token) {
  const response = await fetch(`${API_URL}/goals/${goalId}/complete`, {
    method: 'PATCH',
    headers: { 'Authorization': `Bearer ${token}` }
  })
  if (!response.ok) throw new Error('Failed to complete goal')
  return await response.json()
}

export async function deleteGoal(goalId, token) {
  const response = await fetch(`${API_URL}/goals/${goalId}`, {
    method: 'DELETE',
    headers: { 'Authorization': `Bearer ${token}` }
  })
  if (!response.ok) throw new Error('Failed to delete goal')
  return await response.json()
}