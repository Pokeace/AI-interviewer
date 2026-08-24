<script setup>
import {nextTick, onBeforeUnmount, onMounted, ref, useTemplateRef, watch} from "vue";
import api from "@/js/http/api.js";
import Character from "@/components/character/Character.vue";
import {useRoute} from "vue-router";
import {useUserStore} from "@/stores/user.js";

const characters = ref([])
const isLoading = ref(false)
const hasCharacters = ref(true)
const sentinelRef = useTemplateRef('sentinel-ref')
const route = useRoute()
const user = useUserStore()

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
    const res = await api.get('/api/homepage/index/', {
      params: {
        items_count: characters.value.length,
        search_query: route.query.q || '',
      }
    })
    const data = res.data
    if (data.result === 'success') {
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

function reset() {
  characters.value = []
  isLoading.value = false
  hasCharacters.value = true
  loadMore()
}

watch(() => route.query.q, newQ => {
  reset()
})

onBeforeUnmount(() => {
  observer?.disconnect()
})
</script>

<template>
  <div class="home-page">
    <section class="home-hero page-wrap">
      <div class="hero-copy">
        <div class="eyebrow">AI Interview Studio</div>
        <h1 class="display-type">把每一次回答，<br><span>练成下一次机会。</span></h1>
        <p>选择岗位面试官，导入真实面经，在连续追问中训练表达、判断和复盘能力。</p>
        <div class="hero-actions">
          <RouterLink
            :to="user.isLogin() ? {name: 'create-index'} : {name: 'user-account-register-index'}"
            class="primary-action"
          >
            {{ user.isLogin() ? '创建专属面试官' : '开始第一次模拟面试' }}
          </RouterLink>
          <a href="#interviewer-pool" class="secondary-action">浏览面试官</a>
        </div>
      </div>

      <div class="interview-track" aria-label="模拟面试流程">
        <div class="track-head">
          <span class="utility-type">Interview workflow</span>
          <strong>实时评估轨道</strong>
        </div>
        <ol>
          <li class="is-complete">
            <span class="track-node">01</span>
            <div><strong>岗位建模</strong><small>面试官设定 · 面经解析</small></div>
          </li>
          <li class="is-active">
            <span class="track-node">02</span>
            <div><strong>连续追问</strong><small>语音 / 文字 · 上下文推演</small></div>
          </li>
          <li>
            <span class="track-node">03</span>
            <div><strong>复盘改进</strong><small>回答记录 · 阶段性总结</small></div>
          </li>
        </ol>
        <div class="track-pulse"><span></span>SESSION READY</div>
      </div>
    </section>

    <section id="interviewer-pool" class="pool-section page-wrap">
      <div class="section-heading">
        <div>
          <div class="eyebrow">Interviewer pool</div>
          <h2 class="display-type">选择你的 AI 面试官</h2>
        </div>
        <p>按岗位方向和真实面经匹配训练场景，点击卡片即可进入模拟面试。</p>
      </div>

      <div v-if="characters.length" class="interviewer-grid">
        <Character
          v-for="character in characters"
          :key="character.id"
          :character="character"
        />
      </div>

      <div v-else-if="!isLoading" class="empty-state">
        <span class="empty-code utility-type">No interviewer yet</span>
        <h3>还没有匹配的面试官</h3>
        <p>换一个岗位关键词，或者创建一位带真实面经的专属面试官。</p>
        <RouterLink :to="{name: 'create-index'}" class="primary-action">创建面试官</RouterLink>
      </div>

      <div ref="sentinel-ref" class="sentinel"></div>
      <div v-if="isLoading" class="loading-state"><span></span>正在匹配面试官...</div>
      <div v-else-if="!hasCharacters && characters.length" class="end-state utility-type">All interviewers loaded</div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  padding: 58px 0 80px;
}

.home-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(360px, 0.85fr);
  align-items: center;
  gap: clamp(48px, 7vw, 96px);
  min-height: 480px;
}

.hero-copy h1 {
  max-width: 720px;
  margin: 24px 0 22px;
  color: #111827;
  font-size: clamp(48px, 6.2vw, 86px);
  font-weight: 800;
  line-height: 0.98;
}

.hero-copy h1 span {
  color: #2457f5;
}

.hero-copy > p {
  max-width: 610px;
  color: #667085;
  font-size: 17px;
  line-height: 1.85;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 32px;
}

.hero-actions a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  text-decoration: none;
}

.interview-track {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(36, 87, 245, 0.16);
  border-radius: 22px;
  background: #111827;
  color: white;
  padding: 26px;
  box-shadow: 0 28px 70px rgba(16, 24, 40, 0.2);
}

.interview-track::after {
  position: absolute;
  top: -90px;
  right: -80px;
  width: 220px;
  height: 220px;
  border: 1px solid rgba(90, 214, 232, 0.22);
  border-radius: 50%;
  content: "";
  box-shadow: 0 0 0 34px rgba(90, 214, 232, 0.04), 0 0 0 68px rgba(90, 214, 232, 0.025);
}

.track-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 18px;
}

.track-head span {
  color: #5ad6e8;
  font-size: 9px;
}

.track-head strong {
  font-size: 14px;
}

.interview-track ol {
  position: relative;
  display: grid;
  gap: 0;
  margin: 22px 0;
  padding: 0;
  list-style: none;
}

.interview-track ol::before {
  position: absolute;
  top: 28px;
  bottom: 28px;
  left: 19px;
  width: 1px;
  content: "";
  background: rgba(255, 255, 255, 0.14);
}

.interview-track li {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 40px 1fr;
  align-items: center;
  gap: 15px;
  min-height: 78px;
  opacity: 0.52;
}

.interview-track li.is-complete,
.interview-track li.is-active {
  opacity: 1;
}

.track-node {
  display: grid;
  width: 40px;
  height: 40px;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 11px;
  background: #1d2939;
  font: 700 10px Consolas, monospace;
}

.is-complete .track-node {
  color: #111827;
  border-color: #5ad6e8;
  background: #5ad6e8;
}

.is-active .track-node {
  border-color: #6688ff;
  background: #2457f5;
  box-shadow: 0 0 0 7px rgba(36, 87, 245, 0.14);
}

.interview-track li strong,
.interview-track li small {
  display: block;
}

.interview-track li strong {
  font-size: 15px;
}

.interview-track li small {
  margin-top: 5px;
  color: #98a2b3;
  font-size: 11px;
}

.track-pulse {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #98a2b3;
  font: 700 9px Consolas, monospace;
  letter-spacing: 0.1em;
}

.track-pulse span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #5ad6e8;
  box-shadow: 0 0 0 5px rgba(90, 214, 232, 0.1);
}

.pool-section {
  padding-top: 74px;
}

.section-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 42px;
  border-top: 1px solid #dce3ee;
  padding-top: 30px;
}

.section-heading h2 {
  margin: 12px 0 0;
  font-size: clamp(34px, 4vw, 52px);
  line-height: 1;
}

.section-heading > p {
  max-width: 400px;
  margin: 0;
  color: #667085;
  font-size: 14px;
  line-height: 1.8;
}

.interviewer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 24px;
  margin-top: 36px;
}

.empty-state {
  display: flex;
  min-height: 300px;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  margin-top: 36px;
  border: 1px dashed #cbd5e1;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.7);
  text-align: center;
  padding: 42px;
}

.empty-code {
  color: #2457f5;
  font-size: 10px;
}

.empty-state h3 {
  margin: 14px 0 8px;
  font-size: 24px;
}

.empty-state p {
  max-width: 460px;
  margin: 0 0 22px;
  color: #667085;
}

.empty-state a {
  display: inline-flex;
  align-items: center;
  text-decoration: none;
}

.sentinel {
  height: 2px;
}

.loading-state,
.end-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  min-height: 70px;
  color: #667085;
  font-size: 12px;
}

.loading-state span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #2457f5;
  animation: pulse 1.2s ease-in-out infinite;
}

.end-state {
  color: #98a2b3;
  font-size: 9px;
}

@keyframes pulse {
  50% { opacity: 0.25; transform: scale(1.8); }
}

@media (max-width: 1280px) {
  .home-page {
    padding-top: 34px;
  }

  .home-hero {
    grid-template-columns: 1fr;
    min-height: auto;
  }

  .hero-copy h1 {
    font-size: clamp(48px, 11vw, 72px);
  }

  .interview-track {
    max-width: 600px;
  }
}

@media (max-width: 640px) {
  .hero-copy h1 {
    margin-top: 18px;
    font-size: 46px;
  }

  .hero-copy > p {
    font-size: 15px;
  }

  .section-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 16px;
  }

  .interviewer-grid {
    grid-template-columns: 1fr;
  }
}
</style>
