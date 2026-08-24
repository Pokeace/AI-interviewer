<script setup>
import {ref, watch} from "vue";
const props = defineProps(['username'])
const myUsername = ref(props.username)
watch(() => props.username, newVal => { myUsername.value = newVal })
defineExpose({myUsername})
</script>

<template>
  <label class="form-field">
    <span class="form-label">用户名</span>
    <input v-model="myUsername" type="text" class="form-control" autocomplete="username" placeholder="输入用户名">
    <small class="form-hint">作为候选人身份和面试官配置者名称展示。</small>
  </label>
</template>
