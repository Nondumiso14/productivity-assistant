<!--
  CHATVIEW.VUE
  Main chat page — updated to light mode matching login page.
-->
<template>
  <div class="chat-layout">

    <Sidebar
      @new-chat="startNewChat"
      @load-chat="loadChat"
    />

    <div class="chat-main">

      <!-- Header -->
      <div class="chat-header">
        <div class="header-left">
          <div class="online-dot"></div>
          <div>
            <p class="header-title">Study Assistant</p>
            <p class="header-sub">Online — ready to help you study</p>
          </div>
        </div>
      </div>

      <!-- Messages -->
      <ChatBox :messages="messages" />

      <!-- Input -->
      <div class="chat-footer">
        <input
          v-model="userInput"
          type="text"
          placeholder="Ask me anything about your studies..."
          class="chat-input"
          @keyup.enter="sendMessage"
        />
        <button
          @click="sendMessage"
          :disabled="loading"
          class="send-btn"
        >
          {{ loading ? '...' : 'Send' }}
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import {
  sendMessage as sendToBackend,
  getChats,
  getChatMessages,
  getGoals
} from '../services/api'
import Sidebar from '../components/Sidebar.vue'
import ChatBox from '../components/ChatBox.vue'

const router = useRouter()
const store = useUserStore()

const userInput = ref('')
const loading = ref(false)
const messages = ref([])
const currentChatId = ref(null)

onMounted(async () => {
  if (!store.token) {
    router.push('/')
    return
  }
  try {
    const [chats, goals] = await Promise.all([
      getChats(store.token),
      getGoals(store.token)
    ])
    store.setChats(chats)
    store.setGoals(goals)
  } catch (err) {
    console.error('Failed to load data:', err)
  }
})

function startNewChat() {
  messages.value = []
  currentChatId.value = null
  store.setCurrentChat(null)
}

async function loadChat(chatId) {
  try {
    loading.value = true
    const chatMessages = await getChatMessages(chatId, store.token)
    messages.value = chatMessages.map(m => ({
      type: m.role === 'user' ? 'user' : 'agent',
      text: m.content
    }))
    currentChatId.value = chatId
    store.setCurrentChat(chatId)
  } catch (err) {
    console.error('Failed to load chat:', err)
  } finally {
    loading.value = false
  }
}

async function sendMessage() {
  const message = userInput.value.trim()
  if (!message || loading.value) return

  messages.value.push({ type: 'user', text: message })
  userInput.value = ''
  loading.value = true
  messages.value.push({ type: 'typing', text: '' })

  try {
    const response = await sendToBackend(message, store.token, currentChatId.value)

    messages.value = messages.value.filter(m => m.type !== 'typing')
    messages.value.push({ type: 'agent', text: response.response })

    if (!currentChatId.value) {
      currentChatId.value = response.chat_id
      store.setCurrentChat(response.chat_id)
      const chats = await getChats(store.token)
      store.setChats(chats)
    }

    const goals = await getGoals(store.token)
    store.setGoals(goals)

    detectPreferences(message)

  } catch (err) {
    messages.value = messages.value.filter(m => m.type !== 'typing')

    if (err.message === 'SESSION_EXPIRED') {
      store.logout()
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

function detectPreferences(message) {
  const lower = message.toLowerCase()

  if (lower.includes('python')) store.updatePreference('programming language', 'Python')
  if (lower.includes('javascript')) store.updatePreference('programming language', 'JavaScript')
  if (lower.includes('java') && !lower.includes('javascript')) store.updatePreference('programming language', 'Java')
  if (lower.includes('typescript')) store.updatePreference('programming language', 'TypeScript')

  const langMatch = message.match(/(?:i use|i prefer|i code in)\s+([A-Za-z]+)/i)
  if (langMatch) store.updatePreference('programming language', langMatch[1])

  const weakMatch = message.match(/(?:i struggle with|my weakness is)\s+([A-Za-z\s]+?)(?:\.|,|$)/i)
  if (weakMatch) store.updatePreference('weakness', weakMatch[1].trim())

  const uniMatch = message.match(/(?:at|from)\s+([A-Z]{2,})/)
  if (uniMatch) store.updatePreference('university', uniMatch[1])
}
</script>

<style scoped>
/* ── Layout ─────────────────────────────────────────────── */
.chat-layout {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: #f8fafc;
}

.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* ── Header ─────────────────────────────────────────────── */
.chat-header {
  background: #ffffff;
  border-bottom: 1px solid #e2e8f0;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.online-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #16a34a;
}

.header-title {
  color: #0f172a;
  font-size: 14px;
  font-weight: 500;
  margin: 0;
}

.header-sub {
  color: #64748b;
  font-size: 12px;
  margin: 0;
}

/* ── Chat messages area ──────────────────────────────────── */
.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8fafc;
}

/* ── Footer / Input area ─────────────────────────────────── */
.chat-footer {
  background: #ffffff;
  border-top: 1px solid #e2e8f0;
  padding: 14px 20px;
  display: flex;
  gap: 10px;
}

.chat-input {
  flex: 1;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  color: #0f172a;
  border-radius: 10px;
  padding: 10px 14px;
  font-size: 13px;
  outline: none;
  transition: border-color 0.2s;
}

.chat-input:focus {
  border-color: #16a34a;
}

.chat-input::placeholder {
  color: #94a3b8;
}

.send-btn {
  background: #16a34a;
  color: #ffffff;
  border: none;
  border-radius: 10px;
  padding: 10px 20px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.send-btn:hover {
  background: #15803d;
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>