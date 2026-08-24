<script setup>
import Message from "@/components/character/chat_field/chat_history/message/Message.vue";
import {nextTick, onBeforeUnmount, onMounted, useTemplateRef} from "vue";
import api from "@/js/http/api.js";

const props = defineProps(['history', 'friendId', 'character'])
const emit = defineEmits(['pushFrontMessage'])
const scrollRef = useTemplateRef('scroll-ref')
const sentinelRef = useTemplateRef('sentinel-ref')
let isLoading = false
let hasMessages = true
let lastMessageId = 0

function checkSentinelVisible() {
  if (!sentinelRef.value) return false
  const sentinelRect = sentinelRef.value.getBoundingClientRect()
  const scrollRect = scrollRef.value.getBoundingClientRect()
  return sentinelRect.top < scrollRect.bottom && sentinelRect.bottom > scrollRect.top
}

async function loadMore() {
  if (isLoading || !hasMessages) return
  isLoading = true
  let newMessages = []
  try {
    const res = await api.get('/api/friend/message/get_history/', {params: {last_message_id: lastMessageId, friend_id: props.friendId}})
    if (res.data.result === 'success') newMessages = res.data.messages
  } catch (err) {
  } finally {
    isLoading = false
    if (newMessages.length === 0) {
      hasMessages = false
    } else {
      const oldHeight = scrollRef.value.scrollHeight
      const oldTop = scrollRef.value.scrollTop
      for (const m of newMessages) {
        emit('pushFrontMessage', {role: 'ai', content: m.output, id: crypto.randomUUID()})
        emit('pushFrontMessage', {role: 'user', content: m.user_message, id: crypto.randomUUID()})
        lastMessageId = m.id
      }
      await nextTick()
      scrollRef.value.scrollTop = oldTop + scrollRef.value.scrollHeight - oldHeight
      if (checkSentinelVisible()) await loadMore()
    }
  }
}

let observer = null
onMounted(async () => {
  await loadMore()
  observer = new IntersectionObserver(entries => {
    entries.forEach(entry => entry.isIntersecting && loadMore())
  }, {root: scrollRef.value, rootMargin: '2px', threshold: 0})
  observer.observe(sentinelRef.value)
})

onBeforeUnmount(() => observer?.disconnect())

async function scrollToBottom() {
  await nextTick()
  scrollRef.value.scrollTop = scrollRef.value.scrollHeight
}

defineExpose({scrollToBottom})
</script>

<template>
  <div ref="scroll-ref" class="chat-history">
    <div ref="sentinel-ref" class="history-sentinel"></div>
    <div v-if="history.length === 0" class="ready-state">
      <span class="ready-icon">AI</span>
      <h4 class="display-type">面试已就绪</h4>
      <p>输入“开始面试”，或用一句话介绍你的目标岗位与当前背景。</p>
      <div><span>建议</span> 回答时尽量使用 STAR 结构</div>
    </div>
    <Message v-for="message in history" :key="message.id" :message="message" :character="character" />
  </div>
</template>

<style scoped>
.chat-history { flex: 1; min-height: 0; overflow-y: auto; padding: 24px 26px 14px; scrollbar-color: #cbd5e1 transparent; scrollbar-width: thin; }
.history-sentinel { height: 2px; }
.ready-state { display: grid; max-width: 360px; justify-items: center; margin: 54px auto 28px; color: #667085; text-align: center; }
.ready-icon { display: grid; width: 52px; height: 52px; place-items: center; border-radius: 15px; color: white; background: #2457f5; font: 800 13px/1 Consolas, monospace; box-shadow: 0 11px 25px rgba(36, 87, 245, 0.2); }
.ready-state h4 { margin: 18px 0 8px; color: #111827; font-size: 24px; }
.ready-state p { margin: 0; font-size: 13px; line-height: 1.7; }
.ready-state div { margin-top: 18px; border: 1px solid #dce3ee; border-radius: 9px; background: white; padding: 9px 11px; font-size: 10px; }
.ready-state div span { margin-right: 7px; color: #2457f5; font-weight: 800; }
@media (max-width: 780px) { .chat-history { padding: 18px 16px 8px; } .ready-state { margin-top: 22px; } }
</style>
