<script setup>
import KeyboardIcon from "@/components/character/icons/KeyboardIcon.vue";
import {onBeforeUnmount, onMounted, ref} from "vue";
import {MicVAD} from "@ricky0123/vad-web";
import api from "@/js/http/api.js";
import CONFIG_API from "@/js/config/config.js";

const emit = defineEmits(['close', 'send', 'stop'])
const isSpeaking = ref(false)
let vadInstance = null

const startRecording = async () => {
  try {
    vadInstance = await MicVAD.new({
      baseAssetPath: CONFIG_API.VAD_URL,
      onSpeechStart: () => {
        isSpeaking.value = true
        emit('stop')
      },
      onSpeechEnd: audio => {
        isSpeaking.value = false
        sendToBackend(float32ToInt16(audio))
      },
      ortConfig: ort => {
        ort.env.wasm.wasmPaths = CONFIG_API.VAD_URL
        ort.env.logLevel = 'error'
      },
      positiveSpeechThreshold: 0.8,
      negativeSpeechThreshold: 0.65,
      minSpeechFrames: 5,
      redemptionFrames: 5,
    })
    await vadInstance.start()
  } catch (e) {
    console.error('VAD 初始化失败:', e)
  }
}

const float32ToInt16 = float32Array => {
  const buffer = new Int16Array(float32Array.length)
  for (let i = 0; i < float32Array.length; i++) {
    const value = Math.max(-1, Math.min(1, float32Array[i]))
    buffer[i] = value < 0 ? value * 0x8000 : value * 0x7fff
  }
  return buffer.buffer
}

const sendToBackend = async arrayBuffer => {
  const formData = new FormData()
  formData.append('audio', new Blob([arrayBuffer], {type: 'audio/pcm'}), 'voice.pcm')
  try {
    const res = await api.post('/api/friend/message/asr/asr/', formData)
    if (res.data.result === 'success') emit('send', null, res.data.text)
  } catch (err) {
    console.error(err)
  }
}

onMounted(startRecording)
onBeforeUnmount(() => {
  vadInstance?.destroy()
  vadInstance = null
})
</script>

<template>
  <div class="voice-composer">
    <div class="voice-status">
      <span class="record-dot"></span>
      <div>
        <strong>{{ isSpeaking ? '正在聆听你的回答' : '语音回答已开启' }}</strong>
        <small>{{ isSpeaking ? '停止说话后将自动发送' : '请自然作答，系统会自动识别语音' }}</small>
      </div>
    </div>
    <div class="waveform" :class="{speaking: isSpeaking}">
      <i v-for="i in 28" :key="i" :style="{animationDelay: `${i * 0.06}s`}"></i>
    </div>
    <button type="button" @click="emit('close')" aria-label="切换到文字回答"><KeyboardIcon /></button>
  </div>
</template>

<style scoped>
.voice-composer { display: grid; flex: 0 0 auto; min-height: 98px; grid-template-columns: auto 1fr 42px; align-items: center; gap: 18px; border-top: 1px solid #e5eaf2; background: white; padding: 16px 20px; }
.voice-status { display: flex; align-items: center; gap: 10px; }
.record-dot { width: 10px; height: 10px; border-radius: 50%; background: #ff7b54; box-shadow: 0 0 0 5px rgba(255, 123, 84, 0.12); }
.voice-status div { display: grid; gap: 4px; }
.voice-status strong { color: #111827; font-size: 11px; }
.voice-status small { color: #98a2b3; font-size: 9px; }
.waveform { display: flex; height: 30px; align-items: center; justify-content: center; gap: 3px; }
.waveform i { width: 2px; height: 5px; border-radius: 2px; background: #cbd5e1; }
.waveform.speaking i { background: #2457f5; animation: wave 0.58s ease-in-out infinite alternate; }
.voice-composer button { display: grid; width: 42px; height: 42px; place-items: center; border: 0; border-radius: 11px; background: #2457f5; cursor: pointer; }
@keyframes wave { from { height: 5px; opacity: 0.42; } to { height: 25px; opacity: 1; } }
@media (max-width: 780px) { .voice-composer { min-height: 88px; grid-template-columns: 1fr 42px; gap: 10px; padding: 12px; } .waveform { display: none; } }
</style>
