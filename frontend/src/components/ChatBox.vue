<!--
  CHATBOX.VUE
  Displays all the messages.
  Receives the messages array as a prop from ChatView.
  Uses MessageBubble component to render each message.
-->
<template>
  <div
    id="chat-scroll"
    ref="chatScroll"
    class="flex-1 overflow-y-auto flex flex-col gap-4"
    style="padding:20px; background:#0a0a0a;"
  >
    <!--
      v-for loops through the messages array
      and renders a MessageBubble for each one.
      :type and :text pass data into the MessageBubble component.
    -->
    <MessageBubble
      v-for="(msg, index) in messages"
      :key="index"
      :type="msg.type"
      :text="msg.text"
    />
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import MessageBubble from './MessageBubble.vue'

// Props — receives messages array from ChatView
const props = defineProps({
  messages: {
    type: Array,
    required: true
  }
})

// ref to the scroll container — used to scroll to bottom
const chatScroll = ref(null)

/*
  watch — watches the messages array for changes.
  Every time a new message is added, this runs automatically.

  nextTick — waits for Vue to finish updating the DOM
  before scrolling. Without this the scroll happens
  before the new message is rendered.
*/
watch(
  () => props.messages.length,
  async () => {
    await nextTick()
    if (chatScroll.value) {
      chatScroll.value.scrollTop = chatScroll.value.scrollHeight
    }
  }
)
</script>