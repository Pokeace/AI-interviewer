<script setup>
import Photo from "@/views/create/character/components/Photo.vue";
import Name from "@/views/create/character/components/Name.vue";
import Profile from "@/views/create/character/components/Profile.vue";
import BackgroundImage from "@/views/create/character/components/BackgroundImage.vue";
import {onMounted, ref, useTemplateRef} from "vue";
import {base64ToFile} from "@/js/utils/base64_to_file.js";
import api from "@/js/http/api.js";
import {useRouter} from "vue-router";
import {useUserStore} from "@/stores/user.js";
import Voice from "@/views/create/character/components/Voice.vue";
import ExperienceUpload from "@/views/create/character/components/ExperienceUpload.vue";

const user = useUserStore()
const router = useRouter()

const photoRef = useTemplateRef('photo-ref')
const nameRef = useTemplateRef('name-ref')
const voiceRef = useTemplateRef('voice-ref')
const profileRef = useTemplateRef('profile-ref')
const backgroundImageRef = useTemplateRef('background-image-ref')
const experienceRef = useTemplateRef('experience-ref')
const errorMessage = ref('')

const voices = ref([])
const curVoiceId = ref(null)

onMounted(async () => {
  try {
    const res = await api.get('/api/create/character/voice/get_list/', {})
    const data = res.data
    if (data.result === 'success') {
      voices.value = data.voices
      curVoiceId.value = data.voices[0]?.id || null
    }
  } catch (err) {
    console.error(err)
  }
})

async function handleCreate() {
  const photo = photoRef.value.myPhoto
  const name = nameRef.value.myName?.trim()
  const voice = voiceRef.value.myVoice
  const profile = profileRef.value.myProfile?.trim()
  const backgroundImage = backgroundImageRef.value.myBackgroundImage
  const interviewExperience = experienceRef.value.myFile

  errorMessage.value = ''
  if (!photo) {
    errorMessage.value = '请上传面试官头像'
  } else if (!name) {
    errorMessage.value = '请填写面试官名称'
  } else if (!voice) {
    errorMessage.value = '请选择面试语音'
  } else if (!profile) {
    errorMessage.value = '请填写岗位方向与面试风格'
  } else if (!backgroundImage) {
    errorMessage.value = '请上传面试场景封面'
  } else {
    const formData = new FormData()
    formData.append('name', name)
    formData.append('voice_id', voice)
    formData.append('profile', profile)
    formData.append('photo', base64ToFile(photo, 'photo.png'))
    formData.append('background_image', base64ToFile(backgroundImage, 'background_image.png'))
    if (interviewExperience) {
      formData.append('interview_experience', interviewExperience)
    }

    try {
      const res = await api.post('/api/create/character/create/', formData)
      const data = res.data
      if (data.result === 'success') {
        await router.push({
          name: 'user-space-index',
          params: {
            user_id: user.id,
          }
        })
      } else {
        errorMessage.value = data.result
      }
    } catch (err) {
      errorMessage.value = err.response?.data?.result || '创建失败，请检查网络后重试'
    }
  }
}
</script>

<template>
  <div class="builder-page page-wrap">
    <header class="builder-heading">
      <div>
        <div class="eyebrow">Build interviewer</div>
        <h1 class="display-type">创建 AI 面试官</h1>
      </div>
      <p>定义岗位方向、面试风格与真实面经，建立一个可重复训练的模拟面试场景。</p>
    </header>

    <div class="builder-layout">
      <aside class="builder-guide">
        <div class="guide-sticky">
          <span class="utility-type">Configuration track</span>
          <ol>
            <li class="is-active"><b>01</b><span><strong>面试官身份</strong><small>头像、名称、岗位设定</small></span></li>
            <li><b>02</b><span><strong>面试场景</strong><small>语音、封面、真实面经</small></span></li>
            <li><b>03</b><span><strong>开始训练</strong><small>连续追问与回答复盘</small></span></li>
          </ol>
          <div class="guide-note"><span></span>面经文件仅用于生成面试问题，不会在公开卡片中展示。</div>
        </div>
      </aside>

      <form class="builder-form" @submit.prevent="handleCreate">
        <section class="form-section">
          <div class="section-index utility-type">01 · Identity</div>
          <h2 class="display-type">面试官身份</h2>
          <div class="section-grid">
            <Photo ref="photo-ref" />
            <Name ref="name-ref" />
          </div>
          <Profile ref="profile-ref" />
        </section>

        <section class="form-section">
          <div class="section-index utility-type">02 · Interview setup</div>
          <h2 class="display-type">面试场景配置</h2>
          <Voice ref="voice-ref" :voices="voices" :curVoiceId="curVoiceId" />
          <BackgroundImage ref="background-image-ref" />
          <ExperienceUpload ref="experience-ref" />
        </section>

        <div class="form-footer">
          <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>
          <button type="submit" class="primary-action">保存并创建面试官 <span>→</span></button>
        </div>
      </form>
    </div>
  </div>
</template>

<style>
.builder-page {
  padding: 54px 0 90px;
}

.builder-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 40px;
  border-bottom: 1px solid #dce3ee;
  padding-bottom: 28px;
}

.builder-heading h1 {
  margin: 13px 0 0;
  font-size: clamp(42px, 5vw, 64px);
  line-height: 1;
}

.builder-heading > p {
  max-width: 460px;
  margin: 0;
  color: #667085;
  font-size: 14px;
  line-height: 1.8;
}

.builder-layout {
  display: grid;
  grid-template-columns: 260px minmax(0, 720px);
  justify-content: center;
  gap: clamp(36px, 6vw, 78px);
  margin-top: 42px;
}

.guide-sticky {
  position: sticky;
  top: 116px;
  border-radius: 18px;
  color: white;
  background: #111827;
  padding: 24px;
  box-shadow: 0 22px 48px rgba(16, 24, 40, 0.16);
}

.guide-sticky > span {
  color: #5ad6e8;
  font-size: 9px;
}

.guide-sticky ol {
  display: grid;
  gap: 20px;
  margin: 26px 0;
  padding: 0;
  list-style: none;
}

.guide-sticky li {
  display: grid;
  grid-template-columns: 30px 1fr;
  gap: 11px;
  opacity: 0.48;
}

.guide-sticky li.is-active {
  opacity: 1;
}

.guide-sticky b {
  color: #5ad6e8;
  font: 700 10px Consolas, monospace;
}

.guide-sticky strong,
.guide-sticky small {
  display: block;
}

.guide-sticky strong {
  font-size: 13px;
}

.guide-sticky small {
  margin-top: 5px;
  color: #98a2b3;
  font-size: 10px;
  line-height: 1.4;
}

.guide-note {
  display: flex;
  gap: 9px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  color: #98a2b3;
  padding-top: 17px;
  font-size: 10px;
  line-height: 1.6;
}

.guide-note span {
  width: 7px;
  height: 7px;
  flex: 0 0 7px;
  margin-top: 4px;
  border-radius: 50%;
  background: #5ad6e8;
}

.builder-form {
  display: grid;
  gap: 22px;
}

.form-section {
  display: grid;
  gap: 24px;
  border: 1px solid #dce3ee;
  border-radius: 19px;
  background: white;
  padding: clamp(22px, 4vw, 34px);
  box-shadow: 0 14px 38px rgba(16, 24, 40, 0.055);
}

.section-index {
  color: #2457f5;
  font-size: 9px;
}

.form-section h2 {
  margin: -12px 0 0;
  font-size: 30px;
}

.section-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: end;
  gap: 22px;
}

.form-footer {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 18px;
  padding-top: 4px;
}

.form-error {
  margin: 0 auto 0 0;
  color: #c43232;
  font-size: 12px;
}

.form-footer .primary-action span {
  margin-left: 24px;
}

@media (max-width: 900px) {
  .builder-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 16px;
  }

  .builder-layout {
    grid-template-columns: 1fr;
  }

  .builder-guide {
    display: none;
  }
}

@media (max-width: 620px) {
  .builder-page {
    padding-top: 34px;
  }

  .section-grid {
    grid-template-columns: 1fr;
  }

  .form-footer {
    align-items: stretch;
    flex-direction: column;
  }
}
</style>
