<!--
  LOGINVIEW.VUE
  This is the login and register page.
  It replaces our old index.html and auth.js files.

  In Vue, a component has three sections:
  <template> — what the user sees (the HTML)
  <script>   — the logic (the JavaScript)
  <style>    — the styling (optional, we use Tailwind)

  <script setup> is the modern Vue 3 way of writing components.
  It is simpler and cleaner than the old Options API.
-->
<template>
  <div
    class="min-h-screen flex items-center justify-center"
    style="background:#0a0a0a;"
  >
    <div
      class="w-full max-w-md rounded-2xl p-10"
      style="background:#111; border:1px solid #1f2937;"
    >

      <!-- Icon -->
      <div class="flex justify-center mb-5">
        <div
          class="w-14 h-14 rounded-xl flex items-center justify-center"
          style="background:#0a0a0a; border:1.5px solid #22c55e;"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7"
            fill="none" viewBox="0 0 24 24"
            stroke="#22c55e" stroke-width="1.5">
            <path stroke-linecap="round" stroke-linejoin="round"
              d="M12 6.042A8.967 8.967 0 006 3.75c-1.052
              0-2.062.18-3 .512v14.25A8.987 8.987 0 016
              18c2.305 0 4.408.867 6 2.292m0-14.25a8.966
              8.966 0 016-2.292c1.052 0 2.062.18 3
              .512v14.25A8.987 8.987 0 0018 18a8.967
              8.967 0 00-6 2.292m0-14.25v14.25" />
          </svg>
        </div>
      </div>

      <!-- Title -->
      <h1 class="text-2xl font-semibold text-center text-white mb-1">
        Productivity Assistant
      </h1>
      <p class="text-center text-sm mb-6" style="color:#4b5563;">
        Your personal AI study companion
      </p>

      <!-- Tabs -->
      <div class="flex border-b mb-6" style="border-color:#1f2937;">
        <button
          :class="activeTab === 'login' ? 'tab-active' : 'tab-inactive'"
          class="flex-1 pb-3 text-sm font-medium transition-colors"
          @click="activeTab = 'login'"
        >
          Login
        </button>
        <button
          :class="activeTab === 'register' ? 'tab-active' : 'tab-inactive'"
          class="flex-1 pb-3 text-sm font-medium transition-colors"
          @click="activeTab = 'register'"
        >
          Register
        </button>
      </div>

      <!-- LOGIN FORM -->
      <div v-if="activeTab === 'login'">
        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#9ca3af;">Username</label>
          <input
            v-model="loginForm.username"
            type="text"
            placeholder="Enter your username"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#0a0a0a; border:1px solid #1f2937; color:#22c55e;"
            @keyup.enter="handleLogin"
          />
        </div>
        <div class="mb-6">
          <label class="block text-sm font-medium mb-2"
            style="color:#9ca3af;">Password</label>
          <input
            v-model="loginForm.password"
            type="password"
            placeholder="Enter your password"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#0a0a0a; border:1px solid #1f2937; color:#22c55e;"
            @keyup.enter="handleLogin"
          />
        </div>

        <p v-if="error" class="text-red-400 text-xs mb-3">
          {{ error }}
        </p>

        <button
          @click="handleLogin"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold transition"
          style="background:#22c55e; color:#0a0a0a;"
        >
          {{ loading ? 'Logging in...' : 'Login →' }}
        </button>
      </div>

      <!-- REGISTER FORM -->
      <div v-else>
        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#9ca3af;">Username</label>
          <input
            v-model="registerForm.username"
            type="text"
            placeholder="Choose a username"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#0a0a0a; border:1px solid #1f2937; color:#22c55e;"
          />
        </div>

        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#9ca3af;">Password</label>
          <input
            v-model="registerForm.password"
            type="password"
            placeholder="Choose a password"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#0a0a0a; border:1px solid #1f2937; color:#22c55e;"
          />
        </div>

        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#9ca3af;">Cohort / Program</label>
          <input
            v-model="registerForm.cohort"
            type="text"
            placeholder="e.g. WIL 2025, Computer Science"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#0a0a0a; border:1px solid #1f2937; color:#22c55e;"
          />
        </div>

        <!-- Premium toggle -->
        <div
          class="mb-6 flex items-center justify-between rounded-lg px-4 py-3"
          style="background:#0a0a0a; border:1px solid #1f2937;"
        >
          <div>
            <p class="text-sm font-medium text-white">Premium Account?</p>
            <p class="text-xs" style="color:#4b5563;">
              Unlock advanced study plans
            </p>
          </div>
          <input
            v-model="registerForm.isPremium"
            type="checkbox"
            class="w-4 h-4 cursor-pointer"
            style="accent-color:#22c55e;"
          />
        </div>

        <p v-if="error" class="text-red-400 text-xs mb-3">
          {{ error }}
        </p>

        <button
          @click="handleRegister"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold transition"
          style="background:#22c55e; color:#0a0a0a;"
        >
          {{ loading ? 'Creating account...' : 'Create Account →' }}
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'
import { login, register } from '../services/api'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('login')
const loading = ref(false)
const error = ref('')

const loginForm = ref({
  username: '',
  password: ''
})

const registerForm = ref({
  username: '',
  password: '',
  cohort: '',
  isPremium: false
})

async function handleLogin() {
  error.value = ''

  if (!loginForm.value.username || !loginForm.value.password) {
    error.value = 'Please enter username and password.'
    return
  }

  loading.value = true

  try {
    const data = await login(
      loginForm.value.username,
      loginForm.value.password
    )
    userStore.setUser(data)
    router.push('/chat')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  error.value = ''

  if (!registerForm.value.username || !registerForm.value.password) {
    error.value = 'Please enter username and password.'
    return
  }

  loading.value = true

  try {
    const data = await register(
      registerForm.value.username,
      registerForm.value.password,
      registerForm.value.cohort,
      registerForm.value.isPremium
    )
    userStore.setUser(data)
    router.push('/chat')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.tab-active {
  color: #22c55e;
  border-bottom: 2px solid #22c55e;
}
.tab-inactive {
  color: #4b5563;
  border-bottom: 2px solid transparent;
}
</style>