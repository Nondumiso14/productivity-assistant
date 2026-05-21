// ============================================================
// VUE ROUTER
// This controls which component shows for which URL.
// Think of it like a receptionist directing visitors
// to the right room based on which door they knock on.
//
// / → LoginView (login and register page)
// /chat → ChatView (the main chat page)
//
// The router also protects /chat — if you are not logged in
// it sends you back to / automatically.
// ============================================================

import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import ChatView from '../views/ChatView.vue'

const routes = [
  {
    path: '/',
    name: 'Login',
    component: LoginView,
    // If already logged in — skip login and go to chat
    beforeEnter: (to, from, next) => {
      const token = localStorage.getItem('token')
      if (token) {
        next('/chat')
      } else {
        next()
      }
    }
  },
  {
    path: '/chat',
    name: 'Chat',
    component: ChatView,
    // Protected route — must be logged in
    beforeEnter: (to, from, next) => {
      const token = localStorage.getItem('token')
      if (!token) {
        next('/')
      } else {
        next()
      }
    }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router