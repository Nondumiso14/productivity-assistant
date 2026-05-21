<!--
  SIDEBAR.VUE
  Full sidebar with chat history and learning goals.
  Matches the Claude-style left drawer layout.
-->
<template>
  <div class="sidebar">

    <!-- Logo -->
    <div class="sidebar-logo">
      <span class="logo-dot">●</span>
      <span class="logo-text">Study Assistant</span>
    </div>

    <!-- User card -->
    <div class="user-card">
      <div class="user-info">
        <p class="user-name">{{ store.displayName }}</p>
        <p class="user-cohort">{{ store.cohort || 'No cohort set' }}</p>
      </div>
      <span :class="['badge', store.isPremium ? 'badge-premium' : 'badge-free']">
        {{ store.isPremium ? '⭐ Premium' : 'Free' }}
      </span>
    </div>

    <div class="divider"></div>

    <!-- Learning Goals -->
    <div class="section">
      <div class="section-header">
        <span class="section-title">LEARNING GOALS</span>
        <button class="add-btn" @click="showAddGoal = !showAddGoal">+</button>
      </div>

      <!-- Add goal form -->
      <div v-if="showAddGoal" class="add-goal-form">
        <input
          v-model="newGoalText"
          placeholder="e.g. Learn machine learning"
          class="goal-input"
          @keyup.enter="handleAddGoal"
        />
        <select v-model="newGoalCategory" class="goal-select">
          <option value="general">General</option>
          <option value="career">Career</option>
          <option value="language">Language</option>
          <option value="project">Project</option>
          <option value="skill">Skill</option>
          <option value="certification">Certification</option>
        </select>
        <button class="save-goal-btn" @click="handleAddGoal">Save</button>
      </div>

      <!-- Goals list -->
      <div v-if="store.goals.length === 0" class="empty-text">
        No goals yet — add one above!
      </div>

      <!-- Active goals -->
      <div
        v-for="goal in store.activeGoals"
        :key="goal.id"
        class="goal-item"
      >
        <button class="goal-check" @click="handleCompleteGoal(goal.id)" title="Mark complete">
          ☐
        </button>
        <div class="goal-content">
          <span class="goal-text">{{ goal.goal }}</span>
          <span class="goal-category">{{ goal.category }}</span>
        </div>
        <button class="goal-delete" @click="handleDeleteGoal(goal.id)">×</button>
      </div>

      <!-- Completed goals -->
      <div v-if="store.completedGoals.length > 0">
        <p class="completed-label">Completed</p>
        <div
          v-for="goal in store.completedGoals"
          :key="goal.id"
          class="goal-item completed"
        >
          <span class="goal-check-done">✓</span>
          <span class="goal-text-done">{{ goal.goal }}</span>
          <button class="goal-delete" @click="handleDeleteGoal(goal.id)">×</button>
        </div>
      </div>
    </div>

    <div class="divider"></div>

    <!-- New chat button -->
    <button class="new-chat-btn" @click="$emit('new-chat')">
      + New Chat
    </button>

    <!-- Chat history -->
    <div class="chat-history">

      <!-- Today -->
      <div v-if="store.groupedChats.today.length > 0">
        <p class="history-label">Today</p>
        <div
          v-for="chat in store.groupedChats.today"
          :key="chat.id"
          :class="['chat-item', store.currentChatId === chat.id ? 'chat-item-active' : '']"
          @click="$emit('load-chat', chat.id)"
        >
          <span class="chat-title">{{ chat.title }}</span>
          <button class="chat-delete" @click.stop="handleDeleteChat(chat.id)">×</button>
        </div>
      </div>

      <!-- Yesterday -->
      <div v-if="store.groupedChats.yesterday.length > 0">
        <p class="history-label">Yesterday</p>
        <div
          v-for="chat in store.groupedChats.yesterday"
          :key="chat.id"
          :class="['chat-item', store.currentChatId === chat.id ? 'chat-item-active' : '']"
          @click="$emit('load-chat', chat.id)"
        >
          <span class="chat-title">{{ chat.title }}</span>
          <button class="chat-delete" @click.stop="handleDeleteChat(chat.id)">×</button>
        </div>
      </div>

      <!-- Last week -->
      <div v-if="store.groupedChats.lastWeek.length > 0">
        <p class="history-label">Last Week</p>
        <div
          v-for="chat in store.groupedChats.lastWeek"
          :key="chat.id"
          :class="['chat-item', store.currentChatId === chat.id ? 'chat-item-active' : '']"
          @click="$emit('load-chat', chat.id)"
        >
          <span class="chat-title">{{ chat.title }}</span>
          <button class="chat-delete" @click.stop="handleDeleteChat(chat.id)">×</button>
        </div>
      </div>

      <!-- Older -->
      <div v-if="store.groupedChats.older.length > 0">
        <p class="history-label">Older</p>
        <div
          v-for="chat in store.groupedChats.older"
          :key="chat.id"
          :class="['chat-item', store.currentChatId === chat.id ? 'chat-item-active' : '']"
          @click="$emit('load-chat', chat.id)"
        >
          <span class="chat-title">{{ chat.title }}</span>
          <button class="chat-delete" @click.stop="handleDeleteChat(chat.id)">×</button>
        </div>
      </div>

      <!-- Empty state -->
      <div v-if="store.chats.length === 0" class="empty-text">
        No chats yet — start a conversation!
      </div>

    </div>

    <!-- Spacer -->
    <div style="flex:1;"></div>

    <!-- Logout -->
    <button class="logout-btn" @click="handleLogout">Logout</button>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { addGoal, completeGoal, deleteGoal, deleteChat } from '../services/api'

const router = useRouter()
const store = useUserStore()

const showAddGoal = ref(false)
const newGoalText = ref('')
const newGoalCategory = ref('general')

defineEmits(['new-chat', 'load-chat'])

async function handleAddGoal() {
  if (!newGoalText.value.trim()) return
  try {
    const goal = await addGoal(newGoalText.value.trim(), newGoalCategory.value, store.token)
    store.addGoalToStore(goal)
    newGoalText.value = ''
    showAddGoal.value = false
  } catch (err) {
    console.error('Failed to add goal:', err)
  }
}

async function handleCompleteGoal(goalId) {
  try {
    await completeGoal(goalId, store.token)
    store.markGoalComplete(goalId)
  } catch (err) {
    console.error('Failed to complete goal:', err)
  }
}

async function handleDeleteGoal(goalId) {
  try {
    await deleteGoal(goalId, store.token)
    store.removeGoal(goalId)
  } catch (err) {
    console.error('Failed to delete goal:', err)
  }
}

async function handleDeleteChat(chatId) {
  try {
    await deleteChat(chatId, store.token)
    store.removeChat(chatId)
  } catch (err) {
    console.error('Failed to delete chat:', err)
  }
}

function handleLogout() {
  store.logout()
  router.push('/')
}
</script>

<style scoped>
.sidebar {
  width: 260px;
  background: #ffffff;
  border-right: 1px solid #1f2937;
  display: flex;
  flex-direction: column;
  padding: 16px 12px;
  gap: 10px;
  flex-shrink: 0;
  overflow-y: auto;
  height: 100vh;
}
.sidebar::-webkit-scrollbar { width: 3px; }
.sidebar::-webkit-scrollbar-thumb { background: #e2e8f0; }

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 0 8px;
}
.logo-dot { color: #22c55e; font-size: 14px; }
.logo-text { color: #fff; font-size: 15px; font-weight: 600; }

.user-card {
  background: #111;
  border: 1px solid #1f2937;
  border-radius: 10px;
  padding: 10px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.user-name { color: #fff; font-size: 13px; font-weight: 500; margin: 0; }
.user-cohort { color: #6b7280; font-size: 10px; margin: 0; }
.badge {
  font-size: 10px;
  padding: 2px 8px;
  border-radius: 20px;
  font-weight: 500;
}
.badge-premium { background: #052e16; color: #22c55e; border: 1px solid #166534; }
.badge-free { background: #1c1917; color: #78716c; border: 1px solid #292524; }

.divider { border-top: 1px solid #1f2937; }

.section { display: flex; flex-direction: column; gap: 6px; }
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.section-title { color: #4b5563; font-size: 10px; font-weight: 600; letter-spacing: 0.08em; }
.add-btn {
  background: transparent;
  border: 1px solid #1f2937;
  color: #22c55e;
  width: 20px;
  height: 20px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
}

.add-goal-form {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.goal-input {
  background: #0a0a0a;
  border: 1px solid #1f2937;
  color: #22c55e;
  border-radius: 6px;
  padding: 6px 10px;
  font-size: 12px;
  outline: none;
}
.goal-select {
  background: #0a0a0a;
  border: 1px solid #1f2937;
  color: #9ca3af;
  border-radius: 6px;
  padding: 6px 10px;
  font-size: 11px;
  outline: none;
}
.save-goal-btn {
  background: #22c55e;
  color: #0a0a0a;
  border: none;
  border-radius: 6px;
  padding: 6px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.goal-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 8px;
  border-radius: 6px;
  background: #111;
  border: 1px solid #1f2937;
}
.goal-item.completed { opacity: 0.5; }
.goal-check {
  background: transparent;
  border: 1px solid #374151;
  color: #6b7280;
  width: 16px;
  height: 16px;
  border-radius: 3px;
  cursor: pointer;
  font-size: 10px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}
.goal-check-done { color: #22c55e; font-size: 12px; flex-shrink: 0; }
.goal-content { flex: 1; min-width: 0; }
.goal-text { color: #d1d5db; font-size: 11px; display: block; truncate: true; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.goal-text-done { color: #6b7280; font-size: 11px; text-decoration: line-through; flex: 1; }
.goal-category { color: #4b5563; font-size: 9px; }
.goal-delete {
  background: transparent;
  border: none;
  color: #374151;
  cursor: pointer;
  font-size: 14px;
  padding: 0;
  line-height: 1;
  flex-shrink: 0;
}
.goal-delete:hover { color: #ef4444; }
.completed-label { color: #374151; font-size: 10px; margin: 4px 0 2px; }

.new-chat-btn {
  background: #22c55e;
  color: #0a0a0a;
  border: none;
  border-radius: 8px;
  padding: 9px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  text-align: center;
}
.new-chat-btn:hover { background: #16a34a; }

.chat-history { display: flex; flex-direction: column; gap: 2px; }
.history-label {
  color: #374151;
  font-size: 10px;
  font-weight: 600;
  padding: 8px 4px 4px;
  letter-spacing: 0.05em;
}
.chat-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 7px 8px;
  border-radius: 6px;
  cursor: pointer;
  gap: 6px;
}
.chat-item:hover { background: #111; }
.chat-item-active { background: #111; border: 1px solid #1f2937; }
.chat-title {
  color: white;
  font-size: 12px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}
.chat-delete {
  background: transparent;
  border: none;
  color: transparent;
  cursor: pointer;
  font-size: 14px;
  padding: 0;
  flex-shrink: 0;
}
.chat-item:hover .chat-delete { color: #374151; }
.chat-delete:hover { color: #ef4444!important; }

.empty-text { color: #374151; font-size: 11px; padding: 4px 0; }

.logout-btn {
  background: transparent;
  color: #4b5563;
  border: 1px solid #1f2937;
  border-radius: 8px;
  padding: 8px;
  font-size: 12px;
  cursor: pointer;
}
.logout-btn:hover { border-color: #ef4444; color: #ef4444; }
</style>