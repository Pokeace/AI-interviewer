<script setup>
import {useUserStore} from "@/stores/user.js";
import UserSpaceIndex from "@/components/navbar/icons/UserSpaceIndex.vue";
import UserProfileIcon from "@/components/navbar/icons/UserProfileIcon.vue";
import UserLogoutIcon from "@/components/navbar/icons/UserLogoutIcon.vue";
import api from "@/js/http/api.js";
import {useRouter} from "vue-router";

const user = useUserStore()
const router = useRouter()

function closeMenu() {
  const element = document.activeElement
  if (element && element instanceof HTMLElement) element.blur()
}

async function handleLogout() {
  try {
    const res = await api.post('/api/user/account/logout/')
    if (res.data.result === 'success') {
      user.logout()
      await router.push({
        name: 'homepage-index'
      })
    }
  } catch (err) {
  }
}
</script>

<template>
  <div class="dropdown dropdown-end">
    <div tabindex="0" role="button" class="user-trigger" aria-label="打开账户菜单">
      <img :src="user.photo" alt="">
      <span class="user-presence"></span>
    </div>
    <ul tabindex="-1" class="account-menu dropdown-content menu z-50">
      <li class="account-summary">
        <RouterLink @click="closeMenu" :to="{name: 'user-space-index', params: {user_id: user.id}}">
          <img :src="user.photo" alt="">
          <span>
            <strong>{{ user.username }}</strong>
            <small class="utility-type">Candidate profile</small>
          </span>
        </RouterLink>
      </li>
      <li>
        <RouterLink @click="closeMenu" :to="{name: 'user-space-index', params: {user_id: user.id}}">
          <UserSpaceIndex />
          我的面试官
        </RouterLink>
      </li>
      <li>
        <RouterLink @click="closeMenu" :to="{name: 'user-profile-index'}">
          <UserProfileIcon />
          个人资料
        </RouterLink>
      </li>
      <li class="menu-divider"></li>
      <li>
        <button @click="handleLogout" class="logout-button">
          <UserLogoutIcon />
          退出登录
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.user-trigger {
  position: relative;
  width: 42px;
  height: 42px;
  overflow: visible;
  border: 2px solid white;
  border-radius: 12px;
  background: #e8edf6;
  padding: 0;
  box-shadow: 0 6px 18px rgba(16, 24, 40, 0.12);
  cursor: pointer;
}

.user-trigger img {
  width: 100%;
  height: 100%;
  border-radius: 10px;
  object-fit: cover;
}

.user-presence {
  position: absolute;
  right: -3px;
  bottom: -3px;
  width: 12px;
  height: 12px;
  border: 2px solid white;
  border-radius: 50%;
  background: #15a675;
}

.account-menu {
  width: 232px;
  margin-top: 12px;
  border: 1px solid #dce3ee;
  border-radius: 15px;
  background: white;
  padding: 8px;
  box-shadow: 0 24px 60px rgba(16, 24, 40, 0.16);
}

.account-menu :deep(a),
.account-menu button {
  min-height: 44px;
  border-radius: 10px;
  color: #344054;
  font-size: 13px;
  font-weight: 700;
}

.account-summary :deep(a) {
  display: grid;
  grid-template-columns: 42px 1fr;
  gap: 10px;
  min-height: 64px;
  background: #f7f9fc;
}

.account-summary img {
  width: 42px;
  height: 42px;
  border-radius: 11px;
  object-fit: cover;
}

.account-summary strong,
.account-summary small {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.account-summary small {
  margin-top: 3px;
  color: #98a2b3;
  font-size: 9px;
}

.menu-divider {
  height: 1px;
  min-height: 1px;
  margin: 5px 8px;
  background: #edf0f5;
}

.logout-button {
  width: 100%;
  border: 0;
  background: transparent;
  text-align: left;
  cursor: pointer;
}

.logout-button:hover {
  color: #c43232;
  background: #fff3f3;
}
</style>
