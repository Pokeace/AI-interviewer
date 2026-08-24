<script setup>
import {nextTick, onBeforeUnmount, ref, useTemplateRef, watch} from "vue";
import CameraIcon from "@/views/user/profile/components/icon/CameraIcon.vue";
import Croppie from 'croppie'
import 'croppie/croppie.css'

const props = defineProps(['photo'])
const myPhoto = ref(props.photo)
watch(() => props.photo, newVal => { myPhoto.value = newVal })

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
  croppie.bind({url: photo})
}

async function crop() {
  if (!croppie) return
  myPhoto.value = await croppie.result({type: 'base64', size: 'viewport'})
  modalRef.value.close()
}

function onFileChange(event) {
  const file = event.target.files[0]
  event.target.value = ''
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => openModal(reader.result)
  reader.readAsDataURL(file)
}

onBeforeUnmount(() => croppie?.destroy())
defineExpose({myPhoto})
</script>

<template>
  <div class="profile-photo">
    <div class="photo-frame">
      <img :src="myPhoto" alt="个人头像">
      <button type="button" @click="fileInputRef.click()" aria-label="更换头像"><CameraIcon /></button>
    </div>
  </div>

  <input ref="file-input-ref" type="file" accept="image/*" class="hidden" @change="onFileChange">

  <dialog ref="modal-ref" class="modal">
    <div class="modal-box crop-modal transition-none">
      <button @click="modalRef.close()" class="crop-close">✕</button>
      <h3 class="display-type">裁剪个人头像</h3>
      <div ref="croppie-ref" class="crop-stage"></div>
      <div class="crop-actions">
        <button @click="modalRef.close()" class="secondary-action">取消</button>
        <button @click="crop" class="primary-action">使用此头像</button>
      </div>
    </div>
    <form method="dialog" class="modal-backdrop"><button>关闭</button></form>
  </dialog>
</template>

<style scoped>
.photo-frame { position: relative; width: 88px; height: 88px; }
.photo-frame img { width: 88px; height: 88px; border: 4px solid #eef2ff; border-radius: 22px; object-fit: cover; }
.photo-frame > button { position: absolute; right: -5px; bottom: -5px; display: grid; width: 34px; height: 34px; place-items: center; border: 3px solid white; border-radius: 10px; color: white; background: #2457f5; cursor: pointer; }
.crop-modal { position: relative; max-width: 520px; border-radius: 20px; background: white; }
.crop-modal h3 { margin: 4px 0 8px; font-size: 26px; }
.crop-close { position: absolute; top: 14px; right: 14px; display: grid; width: 34px; height: 34px; place-items: center; border: 1px solid #dce3ee; border-radius: 9px; color: #667085; background: white; cursor: pointer; }
.crop-stage { display: flex; flex-direction: column; justify-content: center; margin: 16px 0; }
.crop-actions { display: flex; justify-content: flex-end; gap: 10px; }
</style>
