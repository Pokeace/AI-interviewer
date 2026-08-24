<script setup>
import {nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef} from "vue";
import Character from "@/components/character/Character.vue";
import api from "@/js/http/api.js";

const friends = ref([])
const isLoading = ref(false)
const hasFriends = ref(true)
const sentinelRef = useTemplateRef('sentinel-ref')

function checkSentinelVisible() {  // 判断哨兵是否能被看到
  if (!sentinelRef.value) return false

  const rect = sentinelRef.value.getBoundingClientRect()
  return rect.top < window.innerHeight && rect.bottom > 0
}

async function loadMore() {
  if (isLoading.value || !hasFriends.value) return
  isLoading.value = true

  let newFriends = []
  try {
    const res = await api.get('/api/friend/get_list/', {
      params: {
        items_count: friends.value.length,
      }
    })
    const data = res.data
    if (data.result === 'success') {
      newFriends = data.friends
    }
  } catch (err) {
  } finally {
    isLoading.value = false
    if (newFriends.length === 0) {
      hasFriends.value = false
    } else {
      friends.value.push(...newFriends)
      await nextTick()

      if (checkSentinelVisible()) {
        await loadMore()
      }
    }
  }
}

let observer = null
onMounted(async () => {
  await loadMore()  // 加载新元素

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

  //监听哨兵元素， 每次哨兵被看到时，都会触发一次
  observer.observe(sentinelRef.value)
})

function removeFriend(friendId) {
  friends.value = friends.value.filter(f => f.id !== friendId)
}

onBeforeUnmount(() => {
  observer?.disconnect()  // 解绑监听器
})
</script>

<template>
  <div class="session-page page-wrap">
    <header class="session-heading">
      <div>
        <div class="eyebrow">Interview sessions</div>
        <h1 class="display-type">我的模拟面试</h1>
      </div>
      <p>继续此前的面试上下文，AI 面试官会保留阶段性记录并延续追问。</p>
    </header>

    <div v-if="friends.length" class="session-grid">
      <Character
        v-for="friend in friends"
        :key="friend.id"
        :character="friend.character"
        :canRemoveFriend="true"
        :friendId="friend.id"
        @remove="removeFriend"
      />
    </div>

    <div v-else-if="!isLoading" class="session-empty">
      <span class="utility-type">No active session</span>
      <h2 class="display-type">还没有进行中的模拟面试</h2>
      <p>从面试官广场选择一个岗位方向，开始第一轮问答。</p>
      <RouterLink :to="{name: 'homepage-index'}" class="primary-action">选择面试官</RouterLink>
    </div>

    <div ref="sentinel-ref" class="sentinel"></div>
    <div v-if="isLoading" class="session-status">正在加载面试记录...</div>
    <div v-else-if="!hasFriends && friends.length" class="session-status utility-type">All sessions loaded</div>
  </div>
</template>

<style scoped>
.session-page {
  padding: 54px 0 90px;
}

.session-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 40px;
  border-bottom: 1px solid #dce3ee;
  padding-bottom: 28px;
}

.session-heading h1 {
  margin: 13px 0 0;
  font-size: clamp(42px, 5vw, 64px);
}

.session-heading > p {
  max-width: 440px;
  margin: 0;
  color: #667085;
  font-size: 14px;
  line-height: 1.8;
}

.session-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 24px;
  margin-top: 36px;
}

.session-empty {
  display: flex;
  min-height: 400px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.session-empty > span {
  color: #2457f5;
  font-size: 9px;
}

.session-empty h2 {
  margin: 14px 0 8px;
  font-size: 32px;
}

.session-empty p {
  margin: 0 0 22px;
  color: #667085;
}

.session-empty a {
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.sentinel {
  height: 2px;
}

.session-status {
  min-height: 70px;
  color: #98a2b3;
  padding-top: 24px;
  text-align: center;
  font-size: 11px;
}

@media (max-width: 700px) {
  .session-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 14px;
  }

  .session-grid {
    grid-template-columns: 1fr;
  }
}
</style>
