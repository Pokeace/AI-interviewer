<script setup>
import SendIcon from "@/components/character/icons/SendIcon.vue";
import MicIcon from "@/components/character/icons/MicIcon.vue";
import {onUnmounted, ref, useTemplateRef} from "vue";
import streamApi from "@/js/http/streamApi.js";
import Microphone from "@/components/character/chat_field/input_field/Microphone.vue";

const props = defineProps(['friendId'])
const emit = defineEmits(['pushBackMessage', 'addToLastMessage'])
const inputRef = useTemplateRef('input-ref')
const message = ref('')
let processId = 0
const showMic = ref(false)

let mediaSource = null
let sourceBuffer = null
let audioPlayer = new Audio()
let audioQueue = []
let isUpdating = false

const initAudioStream = () => {
  audioPlayer.pause()
  audioQueue = []
  isUpdating = false
  mediaSource = new MediaSource()
  audioPlayer.src = URL.createObjectURL(mediaSource)
  mediaSource.addEventListener('sourceopen', () => {
    try {
      sourceBuffer = mediaSource.addSourceBuffer('audio/mpeg')
      sourceBuffer.addEventListener('updateend', () => {
        isUpdating = false
        processQueue()
      })
    } catch (e) {
      console.error('MSE AddSourceBuffer Error:', e)
    }
  })
  audioPlayer.play().catch(() => console.error('等待用户交互以播放音频'))
}

const processQueue = () => {
  if (isUpdating || audioQueue.length === 0 || !sourceBuffer || sourceBuffer.updating) return
  isUpdating = true
  try {
    sourceBuffer.appendBuffer(audioQueue.shift())
  } catch (e) {
    console.error('SourceBuffer Append Error:', e)
    isUpdating = false
  }
}

const stopAudio = () => {
  audioPlayer.pause()
  audioQueue = []
  isUpdating = false
  if (mediaSource?.readyState === 'open') {
    try { mediaSource.endOfStream() } catch (e) {}
  }
  mediaSource = null
  if (audioPlayer.src) {
    URL.revokeObjectURL(audioPlayer.src)
    audioPlayer.src = ''
  }
}

const handleAudioChunk = base64Data => {
  try {
    const binaryString = atob(base64Data)
    const bytes = new Uint8Array(binaryString.length)
    for (let i = 0; i < binaryString.length; i++) bytes[i] = binaryString.charCodeAt(i)
    audioQueue.push(bytes)
    processQueue()
  } catch (e) {
    console.error('Base64 Decode Error:', e)
  }
}

onUnmounted(() => stopAudio())

function focus() {
  inputRef.value?.focus()
}

async function handleSend(event, audioMessage) {
  const content = (audioMessage ?? message.value).trim()
  if (!content) return
  initAudioStream()
  const curId = ++processId
  message.value = ''
  emit('pushBackMessage', {role: 'user', content, id: crypto.randomUUID()})
  emit('pushBackMessage', {role: 'ai', content: '', id: crypto.randomUUID()})
  try {
    await streamApi('/api/friend/message/chat/', {
      body: {friend_id: props.friendId, message: content},
      onmessage(data) {
        if (curId !== processId) return
        if (data.content) emit('addToLastMessage', data.content)
        if (data.audio) handleAudioChunk(data.audio)
      },
      onerror() {},
    })
  } catch (err) {}
}

function close() {
  ++processId
  showMic.value = false
  stopAudio()
}

function handleStop() {
  ++processId
  stopAudio()
}

defineExpose({focus, close})
</script>

<template>
  <form v-if="!showMic" @submit.prevent="handleSend" class="answer-composer">
    <div class="composer-label"><span>回答区</span><small>Enter 发送</small></div>
    <div class="composer-row">
      <input ref="input-ref" v-model="message" type="text" placeholder="输入你的回答，例如：我会先从项目背景说起……">
      <button type="button" class="composer-action voice-action" @click="showMic = true" aria-label="切换到语音回答"><MicIcon /></button>
      <button type="submit" class="composer-action send-action" aria-label="发送回答"><SendIcon /></button>
    </div>
  </form>
  <Microphone v-else @close="showMic = false" @send="handleSend" @stop="handleStop" />
</template>

<style scoped>
.answer-composer { flex: 0 0 auto; border-top: 1px solid #e5eaf2; background: white; padding: 13px 20px 18px; }
.composer-label { display: flex; justify-content: space-between; margin: 0 2px 8px; color: #475467; font-size: 10px; font-weight: 800; }
.composer-label small { color: #98a2b3; font: 400 9px/1 Consolas, monospace; }
.composer-row { display: grid; grid-template-columns: minmax(0, 1fr) 42px 42px; gap: 8px; }
.composer-row input { min-width: 0; height: 46px; border: 1px solid #dce3ee; border-radius: 11px; outline: none; background: #f8fafc; padding: 0 14px; color: #111827; font-size: 12px; }
.composer-row input:focus { border-color: #2457f5; background: white; box-shadow: 0 0 0 4px rgba(36, 87, 245, 0.08); }
.composer-action { display: grid; place-items: center; border: 0; border-radius: 11px; cursor: pointer; }
.voice-action { background: #eaf0ff; }
.send-action { background: #2457f5; box-shadow: 0 8px 17px rgba(36, 87, 245, 0.2); }
.voice-action :deep(svg) { color: #2457f5; }
@media (max-width: 780px) { .answer-composer { padding: 10px 12px 12px; } .composer-label small { display: none; } }
</style>
