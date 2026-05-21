<!--
  MESSAGEBUBBLE.VUE
  A single message bubble component.
  We pass data into it using props.

  Props are like function parameters for components.
  The parent passes data in, the component displays it.
-->
<template>
  <!-- User message — green bubble on the right -->
  <div v-if="type === 'user'" class="flex justify-end">
    <div class="bubble-user">
      {{ text }}
    </div>
  </div>

  <!-- Agent message — dark bubble on the left with avatar -->
  <div v-else-if="type === 'agent'" class="flex justify-start items-end gap-2">
    <div class="avatar">AI</div>
    <div class="bubble-agent">{{ text }}</div>
  </div>

  <!-- Typing indicator -->
  <div v-else-if="type === 'typing'" class="flex justify-start items-end gap-2">
    <div class="avatar">AI</div>
    <div class="bubble-agent italic" style="color:#22c55e;">
      <span class="typing-dot">●</span>
      <span class="typing-dot">●</span>
      <span class="typing-dot">●</span>
    </div>
  </div>
</template>

<script setup>
/*
  defineProps tells Vue what data this component expects
  to receive from its parent.

  type: 'user' | 'agent' | 'typing'
  text: the message content
*/
defineProps({
  type: {
    type: String,
    required: true
  },
  text: {
    type: String,
    default: ''
  }
})
</script>

<style scoped>
.bubble-user {
  background: #22c55e;
  color: #0a0a0a;
  padding: 10px 14px;
  border-radius: 14px;
  border-bottom-right-radius: 3px;
  max-width: 60%;
  font-size: 13px;
  font-weight: 500;
  white-space: pre-wrap;
}
.bubble-agent {
  background: #111;
  color: #d1d5db;
  padding: 10px 14px;
  border-radius: 14px;
  border-bottom-left-radius: 3px;
  max-width: 60%;
  font-size: 13px;
  border: 1px solid #1f2937;
  white-space: pre-wrap;
}
.avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #1a1a1a;
  border: 1px solid #22c55e;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 600;
  color: #22c55e;
  flex-shrink: 0;
}
</style>