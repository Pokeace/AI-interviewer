<script setup>
import {nextTick, onBeforeUnmount, ref, useTemplateRef, watch} from "vue";
import CameraIcon from "@/views/user/profile/components/icon/CameraIcon.vue";
import Croppie from 'croppie'
import 'croppie/croppie.css'

const props = defineProps(['photo'])
const myPhoto = ref(props.photo)

watch(() => props.photo, newVal => {
  myPhoto.value = newVal
})

const fileInputRef = useTemplateRef('file-input-ref')
const modalRef = useTemplateRef('modal-ref')
const croppieRef = useTemplateRef('croppie-ref')
let croppie = null

async function openModal(photo) {
  modalRef.value.showModal()
  await nextTick()

  if (!croppie) {
    croppie = new Croppie(croppieRef.value, {
      viewport: {width: 200, height: 200, type: 'square'},
      boundary: {width: 300, height: 300},
      enableOrientation: true,
      enforceBoundary: true,
    })
  }

  croppie.bind({
    url: photo,
  })
}

async function crop() {
  if (!croppie) return

  myPhoto.value = await croppie.result({
    type: 'base64',
    size: 'viewport',
  })

  modalRef.value.close()
}

function onFileChange(e) {
  const file = e.target.files[0]
  e.target.value = ''
  if (!file) return

  const reader = new FileReader()
  reader.onload = () => {
    openModal(reader.result)
  }
  reader.readAsDataURL(file)
}

onBeforeUnmount(() => {
  croppie?.destroy()
})

defineExpose({
  myPhoto,
})
</script>

<template>
  <div class="form-field">
    <span class="form-label">面试官头像</span>
    <button type="button" class="photo-uploader" @click="fileInputRef.click()">
      <span class="photo-preview">
        <img v-if="myPhoto" :src="myPhoto" alt="面试官头像预览">
        <span v-else class="photo-placeholder utility-type">AI</span>
      </span>
      <span class="photo-copy">
        <strong>{{ myPhoto ? '更换头像' : '上传头像' }}</strong>
        <small>建议使用清晰的正方形职业形象</small>
      </span>
      <CameraIcon />
    </button>
  </div>

  <input ref="file-input-ref" type="file" class="hidden" accept="image/*" @change="onFileChange">

  <dialog ref="modal-ref" class="modal crop-modal">
    <div class="modal-box transition-none">
      <button @click="modalRef.close()" class="close-modal" aria-label="关闭">✕</button>
      <div class="eyebrow">Crop portrait</div>
      <h3 class="display-type">裁剪面试官头像</h3>
      <div ref="croppie-ref" class="flex flex-col my-4"></div>
      <div class="modal-action">
        <button @click="modalRef.close()" class="secondary-action">取消</button>
        <button @click="crop" class="primary-action">使用头像</button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
.photo-uploader {
  display: grid;
  grid-template-columns: 72px 1fr 24px;
  align-items: center;
  gap: 14px;
  width: 100%;
  border: 1px solid #dce3ee;
  border-radius: 14px;
  color: #2457f5;
  background: #fbfcfe;
  padding: 12px;
  text-align: left;
  cursor: pointer;
}

.photo-preview {
  display: grid;
  width: 72px;
  height: 72px;
  overflow: hidden;
  place-items: center;
  border-radius: 16px;
  color: #2457f5;
  background: #e9efff;
}

.photo-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.photo-placeholder {
  font-size: 16px;
  font-weight: 800;
}

.photo-copy strong,
.photo-copy small {
  display: block;
}

.photo-copy strong {
  color: #344054;
  font-size: 13px;
}

.photo-copy small {
  margin-top: 5px;
  color: #98a2b3;
  font-size: 11px;
}

.crop-modal .modal-box {
  position: relative;
  border-radius: 18px;
  background: white;
  padding: 28px;
}

.crop-modal h3 {
  margin: 12px 0;
  font-size: 28px;
}

.close-modal {
  position: absolute;
  top: 14px;
  right: 14px;
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 10px;
  background: #f2f4f7;
  cursor: pointer;
}
</style>
