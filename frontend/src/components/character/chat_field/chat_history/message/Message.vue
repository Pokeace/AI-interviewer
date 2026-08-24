<script setup>
import {useUserStore} from "@/stores/user.js";

defineProps(['message', 'character'])
const user = useUserStore()
</script>

<template>
  <article v-if="message.content" class="message-row" :class="message.role === 'ai' ? 'is-ai' : 'is-user'">
    <img :src="message.role === 'ai' ? character.photo : user.photo" :alt="message.role === 'ai' ? character.name : user.username">
    <div class="message-content">
      <span>{{ message.role === 'ai' ? 'AI 面试官' : '我的回答' }}</span>
      <p>{{ message.content }}</p>
    </div>
  </article>
</template>

<style scoped>
.message-row { display: flex; align-items: flex-start; gap: 11px; margin: 0 0 20px; }
.message-row.is-user { flex-direction: row-reverse; }
.message-row > img { width: 34px; height: 34px; flex: 0 0 auto; border: 2px solid white; border-radius: 10px; object-fit: cover; box-shadow: 0 4px 12px rgba(16, 24, 40, 0.1); }
.message-content { display: grid; max-width: min(82%, 520px); gap: 6px; }
.is-user .message-content { justify-items: end; }
.message-content > span { color: #98a2b3; font-size: 9px; font-weight: 700; letter-spacing: 0.04em; }
.message-content p { margin: 0; border: 1px solid #e3e8f0; border-radius: 5px 15px 15px 15px; color: #344054; background: white; padding: 12px 14px; font-size: 13px; line-height: 1.75; white-space: pre-wrap; overflow-wrap: anywhere; box-shadow: 0 4px 13px rgba(16, 24, 40, 0.04); }
.is-user .message-content p { border-color: #2457f5; border-radius: 15px 5px 15px 15px; color: white; background: #2457f5; }
</style>
