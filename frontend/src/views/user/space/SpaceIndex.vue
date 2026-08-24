<script setup>
import UserInfoField from "@/views/user/space/components/UserInfoField.vue";
import {nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef, watch} from "vue";
import {useRoute} from "vue-router";
import api from "@/js/http/api.js";
import Character from "@/components/character/Character.vue";

const userProfile = ref(null)
const characters = ref([])
const isLoading = ref(false)
const hasCharacters = ref(true)
const sentinelRef = useTemplateRef('sentinel-ref')
const route = useRoute()

function reset() {
  userProfile.value = null
  characters.value = []
  isLoading.value = false
  hasCharacters.value = true
  loadMore()
}

watch(() => route.params.user_id, () => {
  reset()
})

function checkSentinelVisible() {  // 判断哨兵是否能被看到
  if (!sentinelRef.value) return false

  const rect = sentinelRef.value.getBoundingClientRect()
  return rect.top < window.innerHeight && rect.bottom > 0
}

async function loadMore() {
  if (isLoading.value || !hasCharacters.value) return
  isLoading.value = true

  let newCharacters = []
  try {
    const res = await api.get('/api/create/character/get_list/', {
      params: {
        items_count: characters.value.length,
        user_id: route.params.user_id,
      }
    })
    const data = res.data
    if (data.result === 'success') {
      userProfile.value = data.user_profile
      newCharacters = data.characters
    }
  } catch (err) {
  } finally {
    isLoading.value = false
    if (newCharacters.length === 0) {
      hasCharacters.value = false
    } else {
      characters.value.push(...newCharacters)
      await nextTick()

      if (checkSentinelVisible()) {
        await loadMore()
      }
    }
  }
}

let observer = null
onMounted(async () => {
  await loadMore()

  observer = new IntersectionObserver(
    entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          loadMore()
        }
      })
    },
    {root: null, rootMargin: '2px', threshold: 0}
  )
  observer.observe(sentinelRef.value)
})

function removeCharacter(characterId) {
  characters.value = characters.value.filter(c => c.id !== characterId)
}

onBeforeUnmount(() => {
  observer?.disconnect()
})
</script>

<template>
  <div class="workspace-page page-wrap">
    <UserInfoField :userProfile="userProfile" />
    <div class="workspace-heading">
      <div>
        <span class="utility-type">Interviewer workspace</span>
        <h2 class="display-type">已配置的面试官</h2>
      </div>
      <RouterLink :to="{name: 'create-index'}" class="primary-action">创建新面试官</RouterLink>
    </div>
    <div class="workspace-grid">
      <Character
        v-for="character in characters"
        :key="character.id"
        :character="character"
        :canEdit="true"
        @remove="removeCharacter"
      />
    </div>
    <div ref="sentinel-ref" class="sentinel"></div>
    <div v-if="isLoading" class="workspace-status">正在加载面试官...</div>
    <div v-else-if="!hasCharacters" class="workspace-status utility-type">All interviewers loaded</div>
  </div>
</template>

<style scoped>
.workspace-page {
  padding: 46px 0 90px;
}

.workspace-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin-top: 50px;
  border-top: 1px solid #dce3ee;
  padding-top: 28px;
}

.workspace-heading span {
  color: #2457f5;
  font-size: 9px;
}

.workspace-heading h2 {
  margin: 11px 0 0;
  font-size: 36px;
}

.workspace-heading a {
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.workspace-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 24px;
  margin-top: 28px;
}

.sentinel {
  height: 2px;
}

.workspace-status {
  min-height: 60px;
  color: #98a2b3;
  padding-top: 24px;
  text-align: center;
  font-size: 10px;
}

@media (max-width: 650px) {
  .workspace-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .workspace-grid {
    grid-template-columns: 1fr;
  }
}
</style>
