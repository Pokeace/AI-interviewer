<script setup>
import {nextTick, onBeforeUnmount, ref, useTemplateRef, watch} from "vue";
import CameraIcon from "@/views/user/profile/components/icon/CameraIcon.vue";
import Croppie from "croppie";

const props = defineProps(['backgroundImage'])
const myBackgroundImage = ref(props.backgroundImage)

watch(() => props.backgroundImage, newVal => {
  myBackgroundImage.value = newVal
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
      viewport: {width: 300, height: 500},
      boundary: {width: 600, height: 600},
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

  myBackgroundImage.value = await croppie.result({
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
  myBackgroundImage,
})
</script>

<template>
  <div class="form-field">
    <span class="form-label">面试场景封面</span>
    <button type="button" class="cover-uploader" @click="fileInputRef.click()">
      <span class="cover-preview">
        <img v-if="myBackgroundImage" :src="myBackgroundImage" alt="面试场景预览">
        <span v-else class="cover-placeholder">
          <span class="utility-type">Interview room</span>
          <strong>上传场景图片</strong>
        </span>
        <span class="cover-action"><CameraIcon /> {{ myBackgroundImage ? '更换封面' : '选择图片' }}</span>
      </span>
    </button>
    <span class="form-hint">将用于面试官卡片和模拟面试背景，建议使用竖版或居中构图。</span>
  </div>

  <input ref="file-input-ref" type="file" class="hidden" accept="image/*" @change="onFileChange">

  <dialog ref="modal-ref" class="modal crop-modal">
    <div class="modal-box transition-none max-w-2xl">
      <button @click="modalRef.close()" class="close-modal" aria-label="关闭">✕</button>
      <div class="eyebrow">Crop interview room</div>
      <h3 class="display-type">裁剪面试场景</h3>
      <div ref="croppie-ref" class="flex flex-col my-4"></div>
      <div class="modal-action">
        <button @click="modalRef.close()" class="secondary-action">取消</button>
        <button @click="crop" class="primary-action">使用封面</button>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
.cover-uploader {
  width: 100%;
  border: 0;
  background: transparent;
  padding: 0;
  text-align: left;
  cursor: pointer;
}

.cover-preview {
  position: relative;
  display: block;
  height: 178px;
  overflow: hidden;
  border: 1px solid #dce3ee;
  border-radius: 15px;
  background: #111827;
}

.cover-preview > img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: white;
  background:
    linear-gradient(rgba(90, 214, 232, 0.08) 1px, transparent 1px),
    linear-gradient(90deg, rgba(90, 214, 232, 0.08) 1px, transparent 1px),
    #111827;
  background-size: 22px 22px;
}

.cover-placeholder span {
  color: #5ad6e8;
  font-size: 9px;
}

.cover-placeholder strong {
  margin-top: 9px;
  font-size: 14px;
}

.cover-action {
  position: absolute;
  right: 12px;
  bottom: 12px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border-radius: 9px;
  color: white;
  background: rgba(17, 24, 39, 0.72);
  padding: 8px 10px;
  font-size: 11px;
  font-weight: 750;
  backdrop-filter: blur(8px);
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
