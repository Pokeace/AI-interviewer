<script setup>
import {ref, useTemplateRef} from "vue";
import {useUserStore} from "@/stores/user.js";
import UpdateIcon from "@/components/character/icons/UpdateIcon.vue";
import RemoveIcon from "@/components/character/icons/RemoveIcon.vue";
import api from "@/js/http/api.js";
import ChatField from "@/components/character/chat_field/ChatField.vue";
import {useRouter} from "vue-router";

const props = defineProps(['character', 'canEdit', 'canRemoveFriend', 'friendId'])
const emit = defineEmits(['remove'])
const user = useUserStore()
const router = useRouter()

async function handleRemoveCharacter() {
  try {
    const res = await api.post('/api/create/character/remove/', {
      character_id: props.character.id,
    })
    if (res.data.result === 'success') {
      emit('remove', props.character.id)
    }
  } catch (err) {
  }
}

async function handleRemoveFriend() {
  try {
    const res = await api.post('/api/friend/remove/', {
      friend_id: props.friendId,
    })
    if (res.data.result === 'success') {
      emit('remove', props.friendId)
    }
  } catch (err) {
  }
}

const chatFieldRef = useTemplateRef('chat-field-ref')
const friend = ref(null)

async function openChatField() {
  if (!user.isLogin()) {
    await router.push({
      name: 'user-account-login-index'
    })
  } else {
    try {
      const res = await api.post('/api/friend/get_or_create/', {
        character_id: props.character.id,
      })
      const data = res.data
      if (data.result === 'success') {
        friend.value = data.friend
        chatFieldRef.value.showModal()
      }
    } catch (err) {
    }
  }
}
</script>

<template>
  <article class="interviewer-card">
    <div class="cover-panel" @click="openChatField">
      <img :src="character.background_image" :alt="`${character.name} 面试场景`">
      <div class="cover-shade"></div>
      <span class="role-code utility-type">AI Interviewer</span>
      <span v-if="character.has_interview_experience" class="experience-badge">面经已配置</span>

      <div v-if="canEdit && character.author.user_id === user.id" class="card-tools">
        <RouterLink @click.stop :to="{name: 'update-character', params: {character_id: character.id}}" aria-label="编辑面试官">
          <UpdateIcon />
        </RouterLink>
        <button @click.stop="handleRemoveCharacter" aria-label="删除面试官">
          <RemoveIcon />
        </button>
      </div>

      <div v-if="canRemoveFriend" class="card-tools">
        <button @click.stop="handleRemoveFriend" aria-label="移除面试记录">
          <RemoveIcon />
        </button>
      </div>
    </div>

    <div class="card-body" @click="openChatField">
      <div class="identity-row">
        <img :src="character.photo" :alt="character.name">
        <div>
          <h3 class="display-type">{{ character.name }}</h3>
          <span>岗位模拟面试官</span>
        </div>
      </div>
      <p>{{ character.profile }}</p>
      <button class="start-button">
        <span class="signal-dot"></span>
        开始模拟面试
        <span aria-hidden="true">→</span>
      </button>
    </div>

    <RouterLink :to="{name: 'user-space-index', params: {user_id: character.author.user_id}}" class="creator-row">
      <img :src="character.author.photo" alt="">
      <span>由 {{ character.author.username }} 配置</span>
      <span class="utility-type">View</span>
    </RouterLink>
    <ChatField ref="chat-field-ref" :friend="friend" />
  </article>
</template>

<style scoped>
.interviewer-card {
  min-width: 0;
  overflow: hidden;
  border: 1px solid #dce3ee;
  border-radius: 18px;
  background: white;
  box-shadow: 0 14px 36px rgba(16, 24, 40, 0.07);
  transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
}

.interviewer-card:hover {
  border-color: rgba(36, 87, 245, 0.38);
  transform: translateY(-4px);
  box-shadow: 0 22px 48px rgba(16, 24, 40, 0.12);
}

.cover-panel {
  position: relative;
  height: 210px;
  overflow: hidden;
  cursor: pointer;
}

.cover-panel > img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 420ms cubic-bezier(.2,.8,.2,1);
}

.interviewer-card:hover .cover-panel > img {
  transform: scale(1.045);
}

.cover-shade {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(9, 18, 38, 0.06), rgba(9, 18, 38, 0.72));
}

.role-code,
.experience-badge {
  position: absolute;
  top: 14px;
  border-radius: 8px;
  backdrop-filter: blur(8px);
}

.role-code {
  left: 14px;
  color: white;
  background: rgba(17, 24, 39, 0.58);
  padding: 8px 9px;
  font-size: 8px;
}

.experience-badge {
  right: 14px;
  color: #073b47;
  background: rgba(90, 214, 232, 0.9);
  padding: 7px 9px;
  font-size: 10px;
  font-weight: 800;
}

.card-tools {
  position: absolute;
  right: 12px;
  bottom: 12px;
  display: flex;
  gap: 6px;
}

.card-tools a,
.card-tools button {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 10px;
  color: white;
  background: rgba(17, 24, 39, 0.56);
  cursor: pointer;
  backdrop-filter: blur(8px);
}

.card-body {
  cursor: pointer;
  padding: 18px 18px 15px;
}

.identity-row {
  display: grid;
  grid-template-columns: 52px 1fr;
  align-items: center;
  gap: 12px;
}

.identity-row img {
  width: 52px;
  height: 52px;
  border: 3px solid #eef2ff;
  border-radius: 14px;
  object-fit: cover;
}

.identity-row h3 {
  overflow: hidden;
  margin: 0;
  font-size: 22px;
  line-height: 1.1;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.identity-row span {
  display: block;
  margin-top: 5px;
  color: #667085;
  font-size: 11px;
}

.card-body > p {
  display: -webkit-box;
  min-height: 67px;
  overflow: hidden;
  margin: 15px 0;
  color: #475467;
  font-size: 13px;
  line-height: 1.7;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.start-button {
  display: grid;
  width: 100%;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 9px;
  min-height: 42px;
  border: 0;
  border-radius: 11px;
  color: #1737a6;
  background: #eef2ff;
  padding: 0 13px;
  text-align: left;
  font-weight: 800;
  cursor: pointer;
}

.signal-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #2457f5;
  box-shadow: 0 0 0 4px rgba(36, 87, 245, 0.12);
}

.creator-row {
  display: grid;
  grid-template-columns: 25px 1fr auto;
  align-items: center;
  gap: 8px;
  border-top: 1px solid #edf0f5;
  color: #667085;
  padding: 12px 18px;
  text-decoration: none;
  font-size: 11px;
}

.creator-row img {
  width: 25px;
  height: 25px;
  border-radius: 8px;
  object-fit: cover;
}

.creator-row span:nth-child(2) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.creator-row .utility-type {
  color: #98a2b3;
  font-size: 8px;
}
</style>
