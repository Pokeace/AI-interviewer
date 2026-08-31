<script setup>
import Photo from "@/views/create/character/components/Photo.vue";
import Name from "@/views/create/character/components/Name.vue";
import Profile from "@/views/create/character/components/Profile.vue";
import BackgroundImage from "@/views/create/character/components/BackgroundImage.vue";
import {onBeforeUnmount, onMounted, ref, useTemplateRef} from "vue";
import {base64ToFile} from "@/js/utils/base64_to_file.js";
import api from "@/js/http/api.js";
import {useRoute, useRouter} from "vue-router";
import {useUserStore} from "@/stores/user.js";
import Voice from "@/views/create/character/components/Voice.vue";
import ExperienceUpload from "@/views/create/character/components/ExperienceUpload.vue";

const user = useUserStore()
const router = useRouter()
const route = useRoute()
const characterId = route.params.character_id
const character = ref(null)

const voices = ref([])
const curVoiceId = ref(null)

async function loadCharacter() {
  try {
    const res = await api.get('/api/create/character/get_single/', {
      params: {
        character_id: characterId,
      }
    })
    const data = res.data
    if (data.result === 'success') {
      character.value = data.character
      voices.value = data.voices
      curVoiceId.value = data.character.voice_id
      startRagPolling()
    }
  } catch (err) {
  }
}

let ragTimer = null

function startRagPolling() {
  const status = character.value?.rag?.status
  if (!['PENDING', 'INDEXING'].includes(status) || ragTimer) return
  ragTimer = window.setInterval(pullRagStatus, 2000)
}

function stopRagPolling() {
  if (ragTimer) window.clearInterval(ragTimer)
  ragTimer = null
}

async function pullRagStatus() {
  if (!character.value) return
  try {
    const res = await api.get('/api/create/character/rag/status/', {
      params: {character_id: characterId},
    })
    if (res.data.result === 'success') {
      character.value.rag = res.data.rag
      if (!['PENDING', 'INDEXING'].includes(res.data.rag.status)) stopRagPolling()
    }
  } catch (err) {
    stopRagPolling()
  }
}

async function handleRebuildRag() {
  errorMessage.value = ''
  try {
    const res = await api.post('/api/create/character/rag/rebuild/', {
      character_id: characterId,
    })
    if (res.data.result === 'success') {
      character.value.rag = res.data.rag
      startRagPolling()
    } else {
      errorMessage.value = res.data.result
    }
  } catch (err) {
    errorMessage.value = err.response?.data?.result || '重新建立索引失败，请稍后重试'
  }
}

onMounted(loadCharacter)
onBeforeUnmount(stopRagPolling)

const photoRef = useTemplateRef('photo-ref')
const nameRef = useTemplateRef('name-ref')
const voiceRef = useTemplateRef('voice-ref')
const profileRef = useTemplateRef('profile-ref')
const backgroundImageRef = useTemplateRef('background-image-ref')
const experienceRef = useTemplateRef('experience-ref')
const errorMessage = ref('')

async function handleUpdate() {
  const photo = photoRef.value.myPhoto
  const name = nameRef.value.myName?.trim()
  const voice = voiceRef.value.myVoice
  const profile = profileRef.value.myProfile?.trim()
  const backgroundImage = backgroundImageRef.value.myBackgroundImage
  const interviewExperience = experienceRef.value.myFile
  const removeInterviewExperience = experienceRef.value.shouldRemove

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
    formData.append('character_id', characterId)
    formData.append('name', name)
    formData.append('voice_id', voice)
    formData.append('profile', profile)

    if (photo !== character.value.photo) {
      formData.append('photo', base64ToFile(photo, 'photo.png'))
    }

    if (backgroundImage !== character.value.background_image) {
      formData.append('background_image', base64ToFile(backgroundImage, 'background_image.png'))
    }

    if (interviewExperience) {
      formData.append('interview_experience', interviewExperience)
    } else if (removeInterviewExperience) {
      formData.append('remove_interview_experience', 'true')
    }

    try {
      const res = await api.post('/api/create/character/update/', formData)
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
      errorMessage.value = err.response?.data?.result || '更新失败，请检查网络后重试'
    }
  }
}
</script>

<template>
  <div v-if="character" class="builder-page page-wrap">
    <header class="builder-heading">
      <div>
        <div class="eyebrow">Refine interviewer</div>
        <h1 class="display-type">更新 AI 面试官</h1>
      </div>
      <p>调整岗位设定、语音与参考面经。新的配置会在下一轮模拟面试中立即生效。</p>
    </header>

    <div class="builder-layout">
      <aside class="builder-guide">
        <div class="guide-sticky">
          <span class="utility-type">Configuration status</span>
          <ol>
            <li class="is-active"><b>01</b><span><strong>身份信息</strong><small>当前配置可随时更新</small></span></li>
            <li class="is-active"><b>02</b><span><strong>面经资料</strong><small>{{ character.has_interview_experience ? '已配置参考面经' : '尚未上传面经' }}</small></span></li>
            <li><b>03</b><span><strong>开始训练</strong><small>保存后立即应用</small></span></li>
          </ol>
          <div class="guide-note"><span></span>替换面经后，旧文件会被移除，后续问题将使用新资料。</div>
        </div>
      </aside>

      <form class="builder-form" @submit.prevent="handleUpdate">
        <section class="form-section">
          <div class="section-index utility-type">01 · Identity</div>
          <h2 class="display-type">面试官身份</h2>
          <div class="section-grid">
            <Photo ref="photo-ref" :photo="character.photo" />
            <Name ref="name-ref" :name="character.name" />
          </div>
          <Profile ref="profile-ref" :profile="character.profile" />
        </section>

        <section class="form-section">
          <div class="section-index utility-type">02 · Interview setup</div>
          <h2 class="display-type">面试场景配置</h2>
          <Voice ref="voice-ref" :voices="voices" :curVoiceId="curVoiceId" />
          <BackgroundImage ref="background-image-ref" :backgroundImage="character.background_image" />
          <ExperienceUpload
            ref="experience-ref"
            :existingName="character.interview_experience_name"
            :rag="character.rag"
            @rebuild="handleRebuildRag"
          />
        </section>

        <div class="form-footer">
          <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>
          <button type="submit" class="primary-action">保存面试官配置 <span>→</span></button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.guide-sticky li.is-active + li.is-active {
  opacity: 1;
}
</style>
