// ============================================================
// API SERVICE
// All communication with the backend lives here.
// Think of it like a translator between the frontend and backend.
// Every component that needs to talk to the backend
// imports from here — keeping things clean and organised.
// ============================================================

const API_URL = 'http://127.0.0.1:8000'

// ── Auth functions ────────────────────────────────────────

// Register a new user
// isPremium is now passed in so the user can choose
// premium or free when registering
export async function register(username, password, cohort, isPremium = false) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      username,
      password,
      cohort,
      is_premium: isPremium
    })
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Registration failed')
  return data
}

// Login an existing user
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

// ── Chat function ─────────────────────────────────────────

// Send a message and get a response
// Token is passed in the Authorization header
// This is how the backend knows who is sending the message
export async function sendMessage(message, token) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      // Bearer token proves who the user is
      // without sending username and password every time
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ message })
  })

  // If token expired or invalid — redirect to login
  if (response.status === 401) {
    throw new Error('SESSION_EXPIRED')
  }

  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || 'Chat failed')
  return data.response
}