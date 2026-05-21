<!--
  LOGINVIEW.VUE
  Login and register page — light mode with confirm password.
-->
<template>
  <div
    class="min-h-screen flex items-center justify-center"
    style="background:#f8fafc;"
  >
    <div
      class="w-full max-w-md rounded-2xl p-10"
      style="background:#ffffff; border:1px solid #e2e8f0; box-shadow: 0 4px 24px rgba(0,0,0,0.06);"
    >

      <!-- Icon -->
      <div class="flex justify-center mb-5">
        <div
          class="w-14 h-14 rounded-xl flex items-center justify-center"
          style="background:#f1f5f9; border:1.5px solid #16a34a;"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7"
            fill="none" viewBox="0 0 24 24"
            stroke="#16a34a" stroke-width="1.5">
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
      <h1 class="text-2xl font-semibold text-center mb-1"
        style="color:#0f172a;">
        Productivity Assistant
      </h1>
      <p class="text-center text-sm mb-6" style="color:#64748b;">
        Your personal AI study companion
      </p>

      <!-- Tabs -->
      <div class="flex border-b mb-6" style="border-color:#e2e8f0;">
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
            style="color:#334155;">Username</label>
          <input
            v-model="loginForm.username"
            type="text"
            placeholder="Enter your username"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;"
            @keyup.enter="handleLogin"
          />
        </div>
        <div class="mb-6">
          <label class="block text-sm font-medium mb-2"
            style="color:#334155;">Password</label>
          <input
            v-model="loginForm.password"
            type="password"
            placeholder="Enter your password"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;"
            @keyup.enter="handleLogin"
          />
        </div>

        <p v-if="error" class="text-red-500 text-xs mb-3">
          {{ error }}
        </p>

        <button
          @click="handleLogin"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold transition"
          style="background:#16a34a; color:#ffffff;"
        >
          {{ loading ? 'Logging in...' : 'Login →' }}
        </button>
      </div>

      <!-- REGISTER FORM -->
      <div v-else>
        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#334155;">Username</label>
          <input
            v-model="registerForm.username"
            type="text"
            placeholder="Choose a username"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;"
          />
        </div>

        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#334155;">Password</label>
          <input
            v-model="registerForm.password"
            type="password"
            placeholder="Choose a password"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;"
          />
        </div>

        <!-- Confirm Password field -->
        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#334155;">Confirm Password</label>
          <input
            v-model="registerForm.confirmPassword"
            type="password"
            placeholder="Re-enter your password"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            :style="confirmBorderStyle"
          />
          <!--
            Show a live match indicator as the user types.
            Green tick = passwords match.
            Red cross = passwords do not match.
            Only shows when confirmPassword has something typed.
          -->
          <p
            v-if="registerForm.confirmPassword"
            class="text-xs mt-1"
            :style="{ color: passwordsMatch ? '#16a34a' : '#ef4444' }"
          >
            {{ passwordsMatch ? '✓ Passwords match' : '✗ Passwords do not match' }}
          </p>
        </div>

        <div class="mb-4">
          <label class="block text-sm font-medium mb-2"
            style="color:#334155;">Cohort / Program</label>
          <input
            v-model="registerForm.cohort"
            type="text"
            placeholder="e.g. WIL 2025, Computer Science"
            class="w-full rounded-lg px-4 py-3 text-sm focus:outline-none"
            style="background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;"
          />
        </div>

        <!-- Premium toggle -->
        

        

        <button
          @click="handleRegister"
          :disabled="loading"
          class="w-full py-3 rounded-lg text-sm font-semibold transition"
          style="background:#16a34a; color:#ffffff;"
        >
          {{ loading ? 'Creating account...' : 'Create Account →' }}
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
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
  confirmPassword: '',
  cohort: '',
  isPremium: false
})

// ============================================================
// passwordsMatch
// Computed value that checks if password and confirmPassword
// are the same. Updates automatically as the user types.
// ============================================================
const passwordsMatch = computed(() => {
  return registerForm.value.password === registerForm.value.confirmPassword
})

// ============================================================
// confirmBorderStyle
// Changes the confirm password border color dynamically:
// - Default grey border when nothing typed
// - Green border when passwords match
// - Red border when passwords do not match
// ============================================================
const confirmBorderStyle = computed(() => {
  if (!registerForm.value.confirmPassword) {
    return 'background:#f8fafc; border:1px solid #e2e8f0; color:#0f172a;'
  }
  if (passwordsMatch.value) {
    return 'background:#f0fdf4; border:1px solid #16a34a; color:#0f172a;'
  }
  return 'background:#fff1f2; border:1px solid #ef4444; color:#0f172a;'
})

async function handleLogin() {
  error.value = ''
  if (!loginForm.value.username || !loginForm.value.password) {
    error.value = 'Please enter username and password.'
    return
  }
  loading.value = true
  try {
    const data = await login(loginForm.value.username, loginForm.value.password)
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

  // ============================================================
  // Password match check
  // Stops registration if passwords do not match.
  // The user sees a clear error message.
  // ============================================================
  if (!passwordsMatch.value) {
    error.value = 'Passwords do not match. Please try again.'
    return
  }

  // Password length check
  if (registerForm.value.password.length < 6) {
    error.value = 'Password must be at least 6 characters.'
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
  color: #16a34a;
  border-bottom: 2px solid #16a34a;
}
.tab-inactive {
  color: #94a3b8;
  border-bottom: 2px solid transparent;
}
</style>