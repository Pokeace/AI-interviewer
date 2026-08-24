<script setup>
import {ref, watch} from "vue";

const props = defineProps(['voices', 'curVoiceId'])
const myVoice = ref(props.curVoiceId)

watch(() => props.curVoiceId, newVal => {
  myVoice.value = newVal
})

defineExpose({
  myVoice,
})
</script>

<template>
  <label class="form-field">
    <span class="form-label">面试语音</span>
    <select v-model="myVoice" class="form-control">
      <option
          v-for="voice in voices"
          :id="voice.id"
          :value="voice.id"
      >{{ voice.name }}</option>
    </select>
    <span class="form-hint">语音模式下，面试官将使用该音色进行实时提问。</span>
  </label>
</template>

<style scoped>

</style>
