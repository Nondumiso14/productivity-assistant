<!--
  SIDEBAR.VUE
  The sidebar component.
  It reads user data from the Pinia store directly.
  No props needed because it connects to the store itself.

  This is the power of Pinia — any component can access
  the global state without passing data through props.
-->
<template>
  <div
    class="flex flex-col gap-4 flex-shrink-0"
    style="width:260px; background:#0d0d0d;
    border-right:1px solid #1f2937; padding:20px 16px;"
  >

    <!-- Logo -->
    <h1 class="text-white font-semibold flex items-center gap-2"
      style="font-size:16px;">
      <span style="color:#22c55e;">●</span>
      Productivity Assistant
    </h1>

    <hr style="border-color:#1f2937;" />

    <!-- User card -->
    <div style="background:#111; border:1px solid #1f2937;
      border-radius:10px; padding:12px; display:flex;
      flex-direction:column; gap:4px;">

      <!-- Username -->
      <p style="color:#fff; font-size:13px; font-weight:500;">
        {{ userStore.displayName }}
      </p>

      <!-- Cohort -->
      <p style="color:#6b7280; font-size:11px;">
        {{ userStore.cohort || 'No cohort set' }}
      </p>

      <!-- Premium badge -->
      <!--
        :style — dynamic inline style based on isPremium value
        Ternary operator: condition ? valueIfTrue : valueIfFalse
      -->
      <span :style="badgeStyle" style="font-size:10px; padding:2px 8px;
        border-radius:20px; width:fit-content; display:inline-block;">
        {{ userStore.isPremium ? 'Premium Member' : 'Free Member' }}
      </span>
    </div>

    <hr style="border-color:#1f2937;" />

    <!-- Study Profile -->
    <div class="flex flex-col gap-2">
      <p style="color:#4b5563; font-size:11px; text-transform:uppercase;
        letter-spacing:0.05em;">Study Profile</p>

      <!--
        v-if / v-else — shows different content based on
        whether preferences is empty or not
      -->
      <p v-if="Object.keys(userStore.preferences).length === 0"
        style="color:#4b5563; font-size:12px;">
        Nothing saved yet — tell me about your studies!
      </p>

      <!--
        v-for — loops through preferences and renders a card for each.
        This replaces our old forEach loop that manually created DOM elements.
        Vue handles all the DOM updates automatically.

        :key — Vue needs a unique key for each item in a list
        to track changes efficiently.
      -->
      <div
        v-for="(value, key) in userStore.preferences"
        :key="key"
        style="display:flex; align-items:flex-start; gap:8px;
          background:#111; border:1px solid #1f2937; border-radius:8px;
          padding:8px 10px;"
      >
        <div style="width:6px; height:6px; border-radius:50%;
          background:#22c55e; flex-shrink:0; margin-top:3px;"></div>
        <div>
          <p style="color:#6b7280; font-size:10px;">{{ key }}</p>
          <p style="color:#22c55e; font-size:11px; font-weight:500;">
            {{ value }}
          </p>
        </div>
      </div>
    </div>

    <hr style="border-color:#1f2937;" />

    <!-- Spacer pushes buttons to bottom -->
    <div class="flex-1"></div>

    <!-- New Chat button -->
    <button
      @click="$emit('new-chat')"
      style="background:#22c55e; color:#0a0a0a; border:none;
        border-radius:10px; padding:10px; font-size:13px;
        font-weight:600; cursor:pointer; text-align:center;"
    >
      + New Chat
    </button>

    <!-- Logout button -->
    <button
      @click="handleLogout"
      style="background:transparent; color:#4b5563;
        border:1px solid #1f2937; border-radius:10px;
        padding:8px; font-size:12px; cursor:pointer;"
    >
      Logout
    </button>

  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/userStore'

const router = useRouter()
const userStore = useUserStore()

// defineEmits — declares events this component can send to its parent
// The parent listens with @new-chat="someFunction"
defineEmits(['new-chat'])

// Computed badge style based on premium status
const badgeStyle = computed(() => {
  if (userStore.isPremium) {
    return {
      background: '#052e16',
      color: '#22c55e',
      border: '1px solid #166534'
    }
  }
  return {
    background: '#1c1917',
    color: '#78716c',
    border: '1px solid #292524'
  }
})

// Logout — clear store and go to login page
function handleLogout() {
  userStore.logout()
  router.push('/')
}
</script>