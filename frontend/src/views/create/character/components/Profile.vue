<script setup>
import {ref, watch} from "vue";

const props = defineProps(['profile'])
const myProfile = ref(props.profile)

watch(() => props.profile, newVal => {
  myProfile.value = newVal
})

defineExpose({
  myProfile,
})
</script>

<template>
  <label class="form-field">
    <span class="form-label">岗位方向与面试风格</span>
    <textarea
      v-model="myProfile"
      rows="6"
      class="form-control profile-input"
      placeholder="描述岗位级别、技术方向、提问风格和重点考察能力..."
    ></textarea>
    <span class="form-hint">这段设定会成为 AI 面试官的基础行为准则。</span>
  </label>
</template>

<style scoped>
.profile-input {
  min-height: 146px;
  resize: vertical;
}
</style>
