<script setup>
import {ref, watch} from "vue";

const props = defineProps(['name'])
const myName = ref(props.name)

watch(() => props.name, newVal => {
  myName.value = newVal
})

defineExpose({
  myName,
})
</script>

<template>
  <label class="form-field">
    <span class="form-label">面试官名称</span>
    <input v-model="myName" type="text" class="form-control" placeholder="例如：资深 Java 技术面试官">
    <span class="form-hint">使用清晰的岗位或面试方向，方便候选人快速识别。</span>
  </label>
</template>

<style scoped>

</style>
