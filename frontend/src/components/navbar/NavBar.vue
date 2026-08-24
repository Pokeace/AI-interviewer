<script setup>
import HomepageIcon from "@/components/navbar/icons/HomepageIcon.vue";
import FriendIcon from "@/components/navbar/icons/FriendIcon.vue";
import CreateIcon from "@/components/navbar/icons/CreateIcon.vue";
import SearchIcon from "@/components/navbar/icons/SearchIcon.vue";
import BrandMark from "@/components/navbar/BrandMark.vue";
import {useUserStore} from "@/stores/user.js";
import UserMenu from "@/components/navbar/UserMenu.vue";
import {ref, watch} from "vue";
import {useRoute, useRouter} from "vue-router";

const user = useUserStore()
const searchQuery = ref('')
const router = useRouter()
const route = useRoute()

watch(() => route.query.q, newQ => {
  searchQuery.value = newQ || ''
}, {immediate: true})

function handleSearch() {
  router.push({
    name: 'homepage-index',
    query: {q: searchQuery.value.trim()},
  })
}

const navigation = [
  {name: 'homepage-index', label: '面试官广场', caption: '发现岗位面试官', icon: HomepageIcon},
  {name: 'friend-index', label: '我的面试', caption: '继续模拟面试', icon: FriendIcon},
  {name: 'create-index', label: '创建面试官', caption: '配置岗位与面经', icon: CreateIcon},
]
</script>

<template>
  <div class="app-shell">
    <aside class="side-panel">
      <RouterLink :to="{name: 'homepage-index'}" class="brand-lockup">
        <BrandMark class="brand-mark" />
        <span>
          <strong class="display-type">AI Interviewer</strong>
          <small class="utility-type">Interview studio</small>
        </span>
      </RouterLink>

      <div class="side-section-label utility-type">Workspace</div>
      <nav class="side-navigation" aria-label="主要导航">
        <RouterLink
          v-for="item in navigation"
          :key="item.name"
          :to="{name: item.name}"
          active-class="is-active"
          class="side-nav-item"
        >
          <span class="nav-icon"><component :is="item.icon" /></span>
          <span>
            <strong>{{ item.label }}</strong>
            <small>{{ item.caption }}</small>
          </span>
        </RouterLink>
      </nav>

      <div class="side-signal">
        <span class="signal-dot"></span>
        <div>
          <strong>面试训练台已就绪</strong>
          <small>回答、追问、复盘形成闭环</small>
        </div>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <RouterLink :to="{name: 'homepage-index'}" class="mobile-brand" aria-label="AI Interviewer 首页">
          <BrandMark />
        </RouterLink>
        <form @submit.prevent="handleSearch" class="search-box">
          <SearchIcon />
          <input v-model="searchQuery" aria-label="搜索面试官" placeholder="搜索岗位、公司或面试方向" />
          <button type="submit">搜索</button>
        </form>
        <div class="topbar-actions">
          <RouterLink v-if="user.isLogin()" :to="{name: 'create-index'}" class="create-link">
            <CreateIcon />
            <span>创建面试官</span>
          </RouterLink>
          <RouterLink
            v-if="user.hasPulledUserInfo && !user.isLogin()"
            :to="{name: 'user-account-login-index'}"
            class="login-link"
          >
            登录
          </RouterLink>
          <UserMenu v-else-if="user.isLogin()" />
        </div>
      </header>

      <main class="content-stage">
        <slot></slot>
      </main>
    </div>

    <nav class="mobile-navigation" aria-label="移动端导航">
      <RouterLink
        v-for="item in navigation"
        :key="item.name"
        :to="{name: item.name}"
        active-class="is-active"
      >
        <component :is="item.icon" />
        <span>{{ item.label }}</span>
      </RouterLink>
    </nav>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
}

.side-panel {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: 30;
  display: flex;
  width: 248px;
  flex-direction: column;
  border-right: 1px solid #dce3ee;
  background: rgba(255, 255, 255, 0.96);
  padding: 26px 20px 22px;
  backdrop-filter: blur(18px);
}

.brand-lockup {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #2457f5;
  text-decoration: none;
}

.brand-mark {
  width: 42px;
  flex: 0 0 42px;
}

.brand-lockup span {
  display: grid;
  gap: 2px;
}

.brand-lockup strong {
  color: #111827;
  font-size: 18px;
  line-height: 1;
}

.brand-lockup small {
  color: #667085;
  font-size: 9px;
}

.side-section-label {
  margin: 48px 12px 12px;
  color: #98a2b3;
  font-size: 10px;
}

.side-navigation {
  display: grid;
  gap: 7px;
}

.side-nav-item {
  display: grid;
  grid-template-columns: 38px 1fr;
  align-items: center;
  gap: 10px;
  min-height: 62px;
  border: 1px solid transparent;
  border-radius: 14px;
  color: #475467;
  padding: 8px 10px;
  text-decoration: none;
  transition: 160ms ease;
}

.side-nav-item:hover {
  border-color: #dce3ee;
  background: #f8faff;
}

.side-nav-item.is-active {
  color: #1737a6;
  border-color: rgba(36, 87, 245, 0.16);
  background: rgba(36, 87, 245, 0.08);
}

.nav-icon {
  display: grid;
  width: 38px;
  height: 38px;
  place-items: center;
  border-radius: 10px;
  background: white;
  box-shadow: 0 5px 14px rgba(16, 24, 40, 0.06);
}

.side-nav-item strong,
.side-nav-item small {
  display: block;
}

.side-nav-item strong {
  font-size: 14px;
}

.side-nav-item small {
  margin-top: 3px;
  color: #98a2b3;
  font-size: 11px;
}

.side-signal {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-top: auto;
  border-radius: 14px;
  background: #111827;
  color: white;
  padding: 15px;
}

.signal-dot {
  width: 9px;
  height: 9px;
  margin-top: 4px;
  border-radius: 50%;
  background: #5ad6e8;
  box-shadow: 0 0 0 5px rgba(90, 214, 232, 0.12);
}

.side-signal strong,
.side-signal small {
  display: block;
}

.side-signal strong {
  font-size: 12px;
}

.side-signal small {
  margin-top: 5px;
  color: #98a2b3;
  font-size: 10px;
  line-height: 1.5;
}

.main-column {
  min-width: 0;
  margin-left: 248px;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  display: grid;
  grid-template-columns: minmax(260px, 640px) auto;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  min-height: 82px;
  border-bottom: 1px solid rgba(220, 227, 238, 0.88);
  background: rgba(245, 247, 251, 0.88);
  padding: 15px clamp(22px, 4vw, 52px);
  backdrop-filter: blur(18px);
}

.search-box {
  display: grid;
  grid-template-columns: 22px 1fr auto;
  align-items: center;
  gap: 10px;
  height: 50px;
  border: 1px solid #dce3ee;
  border-radius: 13px;
  background: white;
  padding: 0 8px 0 16px;
  box-shadow: 0 8px 24px rgba(16, 24, 40, 0.04);
}

.search-box input {
  min-width: 0;
  border: 0;
  outline: 0;
  color: #111827;
  background: transparent;
}

.search-box input::placeholder {
  color: #98a2b3;
}

.search-box button {
  height: 36px;
  border: 0;
  border-radius: 9px;
  background: #eef2ff;
  color: #2457f5;
  padding: 0 15px;
  font-weight: 750;
  cursor: pointer;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.create-link,
.login-link {
  display: inline-flex;
  min-height: 44px;
  align-items: center;
  gap: 8px;
  border-radius: 11px;
  text-decoration: none;
  font-weight: 750;
}

.create-link {
  color: white;
  background: #2457f5;
  padding: 0 16px;
  box-shadow: 0 10px 22px rgba(36, 87, 245, 0.18);
}

.login-link {
  color: #2457f5;
  padding: 0 12px;
}

.content-stage {
  min-height: calc(100vh - 82px);
}

.mobile-brand,
.mobile-navigation {
  display: none;
}

@media (max-width: 980px) {
  .side-panel {
    display: none;
  }

  .main-column {
    margin-left: 0;
  }

  .topbar {
    grid-template-columns: 42px minmax(160px, 1fr) auto;
    min-height: 72px;
    padding: 11px 16px;
  }

  .mobile-brand {
    display: block;
    width: 40px;
    color: #2457f5;
  }

  .create-link span {
    display: none;
  }

  .create-link {
    width: 42px;
    justify-content: center;
    padding: 0;
  }

  .content-stage {
    padding-bottom: 76px;
  }

  .mobile-navigation {
    position: fixed;
    inset: auto 12px 12px;
    z-index: 40;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    border: 1px solid rgba(220, 227, 238, 0.9);
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.94);
    padding: 7px;
    box-shadow: 0 18px 40px rgba(16, 24, 40, 0.14);
    backdrop-filter: blur(16px);
  }

  .mobile-navigation a {
    display: flex;
    min-height: 50px;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    border-radius: 11px;
    color: #667085;
    text-decoration: none;
    font-size: 10px;
  }

  .mobile-navigation a.is-active {
    color: #2457f5;
    background: #eef2ff;
  }
}

@media (max-width: 640px) {
  .topbar {
    grid-template-columns: 40px 1fr auto;
    gap: 9px;
  }

  .search-box {
    grid-template-columns: 20px 1fr;
    height: 44px;
  }

  .search-box button {
    display: none;
  }

  .topbar-actions {
    gap: 7px;
  }
}
</style>
