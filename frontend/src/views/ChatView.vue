<!--
  CHATVIEW.VUE
  The main chat page.
  This is the most complex component — it manages:
  - Sending and receiving messages
  - Updating the user store with preferences
  - Coordinating between Sidebar and ChatBox components
-->
<template>
  <div class="flex h-screen overflow-hidden" style="background:#0a0a0a;">

    <!--
      Sidebar component.
      @new-chat listens for the new-chat event from Sidebar.
      When it fires, clearChat() runs.
    -->
    <Sidebar @new-chat="clearChat" />

    <!-- Main chat area -->
    <div class="flex flex-col flex-1 overflow-hidden">

      <!-- Header -->
      <div
        class="flex items-center gap-3"
        style="background:#0d0d0d; border-bottom:1px solid #1f2937;
          padding:14px 20px;"
      >
        <div style="width:8px; height:8px; border-radius:50%;
          background:#22c55e;"></div>
        <div>
          <p style="color:#fff; font-size:14px; font-weight:500;">
            Productivity Assistant
          </p>
          <p style="color:#4b5563; font-size:12px;">
            Online — ready to help you study
          </p>
        </div>
      </div>

      <!--
        ChatBox component.
        :messages passes our messages array into ChatBox as a prop.
      -->
      <ChatBox :messages="messages" />

      <!-- Input area -->
      <div
        class="flex gap-3"
        style="background:#0d0d0d; border-top:1px solid #1f2937;
          padding:14px 20px;"
      >
        <input
          v-model="userInput"
          type="text"
          placeholder="Ask me anything about your studies..."
          class="flex-1 text-sm focus:outline-none rounded-lg px-4 py-3"
          style="background:#111; border:1px solid #1f2937; color:#22c55e;"
          @keyup.enter="sendMessage"
          @focus="$event.target.style.borderColor = '#22c55e'"
          @blur="$event.target.style.borderColor = '#1f2937'"
        />
        <button
          @click="sendMessage"
          :disabled="loading"
          class="rounded-lg px-6 py-3 text-sm font-semibold transition"
          style="background:#22c55e; color:#0a0a0a; border:none;
            cursor:pointer;"
        >
          {{ loading ? '...' : 'Send' }}
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { sendMessage as sendToBackend } from '../services/api'
import Sidebar from '../components/Sidebar.vue'
import ChatBox from '../components/ChatBox.vue'

const router = useRouter()
const userStore = useUserStore()

// Reactive state
const userInput = ref('')
const loading = ref(false)

/*
  messages — reactive array of all chat messages.
  Each message has a type ('user', 'agent', 'typing')
  and text content.

  Vue watches this array — when we push a new message,
  the ChatBox component updates automatically.
  No manual DOM manipulation needed!
*/
const messages = ref([])

// ── Send message ──────────────────────────────────────────
async function sendMessage() {
  const message = userInput.value.trim()
  if (!message || loading.value) return

  // Add user message to the array
  messages.value.push({ type: 'user', text: message })
  userInput.value = ''
  loading.value = true

  // Add typing indicator
  messages.value.push({ type: 'typing', text: '' })

  try {
    // Send to backend
    const response = await sendToBackend(message, userStore.token)

    // Remove typing indicator
    messages.value = messages.value.filter(m => m.type !== 'typing')

    // Add agent response
    messages.value.push({ type: 'agent', text: response })

    // Detect and save preferences from the message
    detectPreferences(message)

  } catch (err) {
    messages.value = messages.value.filter(m => m.type !== 'typing')

    // If session expired — logout and redirect
    if (err.message === 'SESSION_EXPIRED') {
      userStore.logout()
      router.push('/')
      return
    }

    messages.value.push({
      type: 'agent',
      text: 'Sorry, something went wrong. Please try again.'
    })
  } finally {
    loading.value = false
  }
}

// ── Detect preferences from user message ─────────────────
/*
  This scans the user message for keywords and
  updates the Pinia store with any preferences found.
  The Sidebar component automatically re-renders
  because it reads directly from the store.
*/
function detectPreferences(message) {
  const lower = message.toLowerCase()

  // Name
  const nameMatch = message.match(/my name is (\w+)/i)
  if (nameMatch) userStore.updatePreference('name', nameMatch[1])

  // Programming language
  if (lower.includes('python'))
    userStore.updatePreference('programming language', 'Python')
  if (lower.includes('javascript'))
    userStore.updatePreference('programming language', 'JavaScript')
  if (lower.includes('java') && !lower.includes('javascript'))
    userStore.updatePreference('programming language', 'Java')
  if (lower.includes('c#'))
    userStore.updatePreference('programming language', 'C#')
  if (lower.includes('typescript'))
    userStore.updatePreference('programming language', 'TypeScript')

  const langMatch = message.match(
    /(?:i use|i prefer|i code in)\s+([A-Za-z]+)/i
  )
  if (langMatch)
    userStore.updatePreference('programming language', langMatch[1])

  // Learning goals
  const goalMatch = message.match(
    /(?:my goal is|i want to become|i am learning)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  )
  if (goalMatch)
    userStore.updatePreference('learning goal', goalMatch[1].trim())

  // Weaknesses
  const weakMatch = message.match(
    /(?:i struggle with|my weakness is|i find.*hard)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  )
  if (weakMatch)
    userStore.updatePreference('weakness', weakMatch[1].trim())

  // Study interests
  const interestMatch = message.match(
    /(?:i am interested in|i enjoy studying)\s+([A-Za-z\s]+?)(?:\.|,|$)/i
  )
  if (interestMatch)
    userStore.updatePreference('study interest', interestMatch[1].trim())

  // University
  const uniMatch = message.match(/(?:at|from)\s+([A-Z]{2,})/)
  if (uniMatch)
    userStore.updatePreference('university', uniMatch[1])

  // Year of study
  const yearMatch = message.match(
    /(?:in my)\s+(first|second|third|fourth)\s+year/i
  )
  if (yearMatch)
    userStore.updatePreference('year of study', yearMatch[1])
}

// ── Clear chat ────────────────────────────────────────────
function clearChat() {
  messages.value = []
}
</script>