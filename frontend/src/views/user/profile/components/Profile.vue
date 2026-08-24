<script setup>
import {ref, watch} from "vue";
const props = defineProps(['profile'])
const myProfile = ref(props.profile)
watch(() => props.profile, newVal => { myProfile.value = newVal })
defineExpose({myProfile})
</script>

<template>
  <label class="form-field">
    <span class="form-label">个人简介</span>
    <textarea v-model="myProfile" rows="5" class="form-control profile-textarea" placeholder="简要介绍你的方向、目标岗位或训练计划"></textarea>
    <small class="form-hint">保持简洁即可，你可以随时回来修改。</small>
  </label>
</template>

<style scoped>.profile-textarea { min-height: 124px; resize: vertical; }</style>
