<script setup>
import {computed, ref, watch} from 'vue'

const props = defineProps({
  existingName: {type: String, default: ''},
  rag: {type: Object, default: null},
})
const emit = defineEmits(['rebuild'])

const selectedFile = ref(null)
const shouldRemove = ref(false)
const localError = ref('')

watch(() => props.existingName, () => {
  selectedFile.value = null
  shouldRemove.value = false
})

const displayName = computed(() => {
  if (selectedFile.value) return selectedFile.value.name
  if (!shouldRemove.value) return props.existingName
  return ''
})

const ragStatusText = computed(() => {
  if (!props.rag || !props.existingName) return ''
  const labels = {
    PENDING: '面经等待建立检索索引',
    DISABLED: '面经检索功能当前已关闭',
    INDEXING: '正在建立面经检索索引…',
    READY: `面经索引已就绪 · ${props.rag.chunk_count || 0} 个片段`,
    ERROR: '面经索引失败',
    EMPTY: '当前没有面经索引',
  }
  return labels[props.rag.status] || ''
})

function chooseFile(event) {
  const file = event.target.files?.[0]
  event.target.value = ''
  localError.value = ''
  if (!file) return

  const extension = `.${file.name.split('.').pop()?.toLowerCase()}`
  if (!['.txt', '.md', '.pdf', '.docx'].includes(extension)) {
    localError.value = '仅支持 TXT、Markdown、PDF 或 DOCX'
    return
  }
  if (file.size > 10 * 1024 * 1024) {
    localError.value = '文件不能超过 10 MB'
    return
  }

  selectedFile.value = file
  shouldRemove.value = false
}

function clearFile() {
  if (selectedFile.value) {
    selectedFile.value = null
  } else if (props.existingName) {
    shouldRemove.value = true
  }
  localError.value = ''
}

defineExpose({
  myFile: selectedFile,
  shouldRemove,
})
</script>

<template>
  <div class="form-field">
    <div>
      <div class="form-label">上传面经 <span>可选</span></div>
      <div class="form-hint">AI 将提取其中的真实问题和岗位重点，用于连续追问。</div>
    </div>

    <label class="experience-dropzone" :class="{'has-file': displayName}">
      <input type="file" accept=".txt,.md,.pdf,.docx" @change="chooseFile">
      <span class="file-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24">
          <path d="M7 3h7l4 4v14H7V3Z" fill="none" stroke="currentColor" stroke-width="1.7"/>
          <path d="M14 3v5h5M9.5 13h5M9.5 16.5h5" fill="none" stroke="currentColor" stroke-width="1.7"/>
        </svg>
      </span>
      <span class="file-copy">
        <strong>{{ displayName || '选择面经文件' }}</strong>
        <small>{{ displayName ? '点击可替换文件' : 'TXT / MD / PDF / DOCX · 最大 10 MB' }}</small>
      </span>
      <span class="upload-cta">{{ displayName ? '替换' : '浏览' }}</span>
    </label>

    <button v-if="displayName" type="button" class="remove-file" @click="clearFile">移除当前面经</button>
    <div
      v-if="ragStatusText && !selectedFile && !shouldRemove"
      class="rag-status"
      :class="`is-${rag.status?.toLowerCase()}`"
    >
      <span>{{ ragStatusText }}</span>
      <small v-if="rag.status === 'ERROR' && rag.error">{{ rag.error }}</small>
      <button v-if="rag.status === 'ERROR'" type="button" @click="emit('rebuild')">重新建立索引</button>
    </div>
    <p v-if="localError" class="file-error">{{ localError }}</p>
  </div>
</template>

<style scoped>
.form-label span {
  margin-left: 5px;
  color: #98a2b3;
  font-size: 11px;
  font-weight: 500;
}

.experience-dropzone {
  display: grid;
  grid-template-columns: 44px 1fr auto;
  align-items: center;
  gap: 13px;
  min-height: 86px;
  border: 1px dashed #b8c3d5;
  border-radius: 14px;
  background: #f9fbff;
  padding: 14px;
  cursor: pointer;
  transition: 160ms ease;
}

.experience-dropzone:hover,
.experience-dropzone.has-file {
  border-color: #6688ff;
  background: #f3f6ff;
}

.experience-dropzone input {
  position: absolute;
  width: 1px;
  height: 1px;
  opacity: 0;
}

.file-icon {
  display: grid;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 12px;
  color: #2457f5;
  background: #e9efff;
}

.file-icon svg {
  width: 24px;
}

.file-copy {
  min-width: 0;
}

.file-copy strong,
.file-copy small {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-copy strong {
  color: #344054;
  font-size: 13px;
}

.file-copy small {
  margin-top: 5px;
  color: #98a2b3;
  font-size: 11px;
}

.upload-cta {
  border-radius: 9px;
  color: #2457f5;
  background: white;
  padding: 8px 11px;
  font-size: 11px;
  font-weight: 800;
  box-shadow: 0 5px 12px rgba(16, 24, 40, 0.06);
}

.remove-file {
  width: fit-content;
  border: 0;
  color: #c43232;
  background: transparent;
  padding: 0;
  font-size: 11px;
  cursor: pointer;
}

.file-error {
  margin: 0;
  color: #c43232;
  font-size: 12px;
}

.rag-status {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  border-radius: 10px;
  color: #475467;
  background: #f2f4f7;
  padding: 10px 12px;
  font-size: 11px;
}

.rag-status.is-ready {
  color: #067647;
  background: #ecfdf3;
}

.rag-status.is-error {
  color: #b42318;
  background: #fef3f2;
}

.rag-status small {
  flex-basis: 100%;
  overflow-wrap: anywhere;
}

.rag-status button {
  border: 0;
  border-bottom: 1px solid currentColor;
  color: inherit;
  background: transparent;
  padding: 0;
  font-size: 11px;
  cursor: pointer;
}
</style>
