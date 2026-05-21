<!--
  MESSAGEBUBBLE.VUE
  Renders a single message bubble with proper markdown formatting.
  Converts **bold**, *italic*, bullet points and line breaks
  into proper HTML so the user never sees raw asterisks.
-->
<template>
  <!-- User message -->
  <div v-if="type === 'user'" class="flex justify-end">
    <div class="bubble-user">{{ text }}</div>
  </div>

  <!-- Agent message — uses v-html to render formatted markdown -->
  <div v-else-if="type === 'agent'" class="flex justify-start items-end gap-2">
    <div class="avatar">AI</div>
    <div class="bubble-agent" v-html="formattedText"></div>
  </div>

  <!-- Typing indicator -->
  <div v-else-if="type === 'typing'" class="flex justify-start items-end gap-2">
    <div class="avatar">AI</div>
    <div class="bubble-agent typing">
      <span class="typing-dot">●</span>
      <span class="typing-dot">●</span>
      <span class="typing-dot">●</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  type: { type: String, required: true },
  text: { type: String, default: '' }
})

const formattedText = computed(() => {
  if (!props.text) return ''

  let text = props.text

  text = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')

  text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  text = text.replace(/__(.+?)__/g, '<strong>$1</strong>')

  text = text.replace(/\*(.+?)\*/g, '<em>$1</em>')
  text = text.replace(/_(.+?)_/g, '<em>$1</em>')

  text = text.replace(/^### (.+)$/gm, '<p class="md-h3">$1</p>')
  text = text.replace(/^## (.+)$/gm, '<p class="md-h2">$1</p>')
  text = text.replace(/^# (.+)$/gm, '<p class="md-h1">$1</p>')

  text = text.replace(/={3,}/g, '<hr class="md-hr"/>')
  text = text.replace(/-{3,}/g, '<hr class="md-divider"/>')

  text = text.replace(/^[-•✦✓☐]\s+(.+)$/gm, '<li>$1</li>')
  text = text.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>')

  text = text.replace(/^☑\s+(.+)$/gm, '<li class="done">✓ $1</li>')

  text = text.replace(/\n\n/g, '</p><p class="md-p">')
  text = text.replace(/\n/g, '<br/>')

  text = `<p class="md-p">${text}</p>`

  return text
})
</script>

<style scoped>
/* ── User bubble ─────────────────────────────────────────── */
.bubble-user {
  background: #16a34a;
  color: #ffffff;
  padding: 10px 14px;
  border-radius: 14px;
  border-bottom-right-radius: 3px;
  max-width: 65%;
  font-size: 13px;
  font-weight: 500;
  white-space: pre-wrap;
}

/* ── Agent bubble ────────────────────────────────────────── */
.bubble-agent {
  background: #ffffff;
  color: #334155;
  padding: 12px 16px;
  border-radius: 14px;
  border-bottom-left-radius: 3px;
  max-width: 65%;
  font-size: 13px;
  border: 1px solid #e2e8f0;
  line-height: 1.6;
}

/* ── Markdown styles ─────────────────────────────────────── */
.bubble-agent :deep(.md-p) {
  margin: 0 0 8px 0;
}
.bubble-agent :deep(.md-h1) {
  color: #0f172a;
  font-size: 16px;
  font-weight: 700;
  margin: 8px 0 4px 0;
}
.bubble-agent :deep(.md-h2) {
  color: #16a34a;
  font-size: 14px;
  font-weight: 700;
  margin: 8px 0 4px 0;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.bubble-agent :deep(.md-h3) {
  color: #334155;
  font-size: 13px;
  font-weight: 600;
  margin: 6px 0 2px 0;
}
.bubble-agent :deep(.md-hr) {
  border: none;
  border-top: 1px solid #16a34a;
  margin: 8px 0;
}
.bubble-agent :deep(.md-divider) {
  border: none;
  border-top: 1px solid #e2e8f0;
  margin: 6px 0;
}
.bubble-agent :deep(ul) {
  padding-left: 16px;
  margin: 4px 0;
}
.bubble-agent :deep(li) {
  margin: 2px 0;
  color: #334155;
}
.bubble-agent :deep(li.done) {
  color: #16a34a;
  list-style: none;
}
.bubble-agent :deep(strong) {
  color: #0f172a;
  font-weight: 600;
}
.bubble-agent :deep(em) {
  color: #64748b;
  font-style: italic;
}

/* ── Avatar ──────────────────────────────────────────────── */
.avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #f0fdf4;
  border: 1px solid #16a34a;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 600;
  color: #16a34a;
  flex-shrink: 0;
}

/* ── Typing indicator ────────────────────────────────────── */
.typing { font-style: italic; color: #16a34a; }
.typing-dot {
  animation: bounce 1.2s infinite;
  display: inline-block;
  margin: 0 1px;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-4px); }
}
</style>