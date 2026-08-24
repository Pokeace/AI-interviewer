<script setup>
import Photo from "@/views/user/profile/components/Photo.vue";
import Username from "@/views/user/profile/components/Username.vue";
import Profile from "@/views/user/profile/components/Profile.vue";
import {useUserStore} from "@/stores/user.js";
import {ref, useTemplateRef} from "vue";
import {base64ToFile} from "@/js/utils/base64_to_file.js";
import api from "@/js/http/api.js";

const user = useUserStore()
const photoRef = useTemplateRef('photo-ref')
const usernameRef = useTemplateRef('username-ref')
const profileRef = useTemplateRef('profile-ref')
const errorMessage = ref('')
const successMessage = ref('')

async function handleUpdate() {
  const photo = photoRef.value.myPhoto
  const username = usernameRef.value.myUsername.trim()
  const profile = profileRef.value.myProfile.trim()
  errorMessage.value = ''
  successMessage.value = ''

  if (!photo) errorMessage.value = '头像不能为空'
  else if (!username) errorMessage.value = '用户名不能为空'
  else if (!profile) errorMessage.value = '简介不能为空'
  else {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('profile', profile)
    if (photo !== user.photo) formData.append('photo', base64ToFile(photo, 'photo.png'))
    try {
      const res = await api.post('/api/user/profile/update/', formData)
      if (res.data.result === 'success') {
        user.setUserInfo(res.data)
        successMessage.value = '候选人资料已更新'
      } else {
        errorMessage.value = res.data.result
      }
    } catch (err) {
      errorMessage.value = '更新失败，请稍后重试'
    }
  }
}
</script>

<template>
  <main class="profile-page page-wrap">
    <header class="profile-heading">
      <div><span class="eyebrow">Candidate profile</span><h1 class="display-type">候选人资料</h1></div>
      <p>完善你的基本信息，让面试工作台保持清晰、专业且易于识别。</p>
    </header>

    <section class="profile-workspace">
      <aside class="profile-aside">
        <span class="utility-type">Profile checkpoint</span>
        <h2 class="display-type">建立你的训练身份</h2>
        <p>头像和简介会展示在个人工作区与面试回答记录中。</p>
        <div class="profile-status"><i></i><span>候选人档案</span><b>ACTIVE</b></div>
      </aside>

      <div class="profile-form">
        <div class="photo-block">
          <Photo ref="photo-ref" :photo="user.photo" />
          <div><strong>个人头像</strong><span>建议使用清晰、正方形的图片</span></div>
        </div>
        <Username ref="username-ref" :username="user.username" />
        <Profile ref="profile-ref" :profile="user.profile" />
        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>
        <p v-if="successMessage" class="success-message">{{ successMessage }}</p>
        <button @click="handleUpdate" class="primary-action">保存候选人资料</button>
      </div>
    </section>
  </main>
</template>

<style scoped>
.profile-page { padding: 56px 0 86px; }
.profile-heading { display: flex; align-items: flex-end; justify-content: space-between; gap: 40px; margin-bottom: 30px; }
.profile-heading h1 { margin: 13px 0 0; font-size: clamp(42px, 5vw, 64px); }
.profile-heading > p { max-width: 430px; margin: 0; color: #667085; font-size: 13px; line-height: 1.75; }
.profile-workspace { display: grid; grid-template-columns: minmax(280px, .65fr) minmax(420px, 1.1fr); overflow: hidden; border: 1px solid #dce3ee; border-radius: 22px; background: white; box-shadow: 0 22px 58px rgba(16, 24, 40, .08); }
.profile-aside { position: relative; overflow: hidden; color: white; background: #111827; padding: 42px; }
.profile-aside::after { position: absolute; right: -90px; bottom: -90px; width: 240px; height: 240px; border: 1px solid rgba(90, 214, 232, .2); border-radius: 50%; content: ""; box-shadow: 0 0 0 38px rgba(90, 214, 232, .035); }
.profile-aside > * { position: relative; z-index: 1; }
.profile-aside .utility-type { color: #5ad6e8; font-size: 9px; }
.profile-aside h2 { margin: 38px 0 14px; font-size: 40px; line-height: 1.05; }
.profile-aside > p { color: #98a2b3; font-size: 13px; line-height: 1.8; }
.profile-status { display: grid; grid-template-columns: 8px 1fr auto; align-items: center; gap: 10px; margin-top: 55px; border-top: 1px solid rgba(255,255,255,.12); padding-top: 18px; font-size: 10px; }
.profile-status i { width: 8px; height: 8px; border-radius: 50%; background: #5ad6e8; box-shadow: 0 0 0 5px rgba(90,214,232,.1); }
.profile-status b { color: #5ad6e8; font: 700 8px Consolas, monospace; }
.profile-form { display: grid; gap: 24px; padding: clamp(30px, 5vw, 56px); }
.photo-block { display: flex; align-items: center; gap: 18px; border-bottom: 1px solid #edf0f5; padding-bottom: 25px; }
.photo-block > div { display: grid; gap: 5px; }
.photo-block strong { font-size: 14px; }
.photo-block span { color: #98a2b3; font-size: 11px; }
.success-message { margin: 0; border-radius: 9px; color: #067647; background: #ecfdf3; padding: 9px 11px; font-size: 11px; }
.profile-form .primary-action { justify-self: start; min-width: 210px; }
@media (max-width: 760px) {
  .profile-page { padding: 34px 0 100px; }
  .profile-heading { align-items: flex-start; flex-direction: column; gap: 13px; }
  .profile-workspace { grid-template-columns: 1fr; }
  .profile-aside { padding: 30px; }
  .profile-aside h2 { margin-top: 24px; }
  .profile-status { margin-top: 30px; }
  .profile-form { padding: 28px 22px; }
}
</style>
