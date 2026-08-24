<script setup>
import {ref} from "vue";
import {useUserStore} from "@/stores/user.js";
import {useRouter} from "vue-router";
import api from "@/js/http/api.js";

const username = ref('')
const password = ref('')
const errorMessage = ref('')
const user = useUserStore()
const router = useRouter()

async function handleLogin() {
  errorMessage.value = ''
  if (!username.value.trim()) errorMessage.value = '用户名不能为空'
  else if (!password.value.trim()) errorMessage.value = '密码不能为空'
  else {
    try {
      const res = await api.post('/api/user/account/login/', {username: username.value, password: password.value})
      if (res.data.result === 'success') {
        user.setAccessToken(res.data.access)
        user.setUserInfo(res.data)
        await router.push({name: 'homepage-index'})
      } else {
        errorMessage.value = res.data.result
      }
    } catch (err) {
      errorMessage.value = '登录服务暂时不可用，请稍后重试'
    }
  }
}
</script>

<template>
  <main class="auth-page page-wrap">
    <aside class="auth-brief">
      <span class="utility-type">Candidate access / AI Interviewer</span>
      <h1 class="display-type">让下一次开口，<br>更接近理想 offer。</h1>
      <p>回到你的模拟面试工作台，继续针对岗位、项目经历和真实面经训练回答。</p>
      <ol class="auth-checkpoints">
        <li><b>01</b><span>选择或创建岗位面试官</span></li>
        <li><b>02</b><span>接受基于面经的连续追问</span></li>
        <li><b>03</b><span>保留回答记录，持续复盘改进</span></li>
      </ol>
    </aside>

    <form class="auth-card" @submit.prevent="handleLogin">
      <span class="eyebrow">Welcome back</span>
      <h2 class="display-type">登录训练台</h2>
      <p>继续你尚未完成的模拟面试与岗位准备。</p>

      <label class="form-field">
        <span class="form-label">用户名</span>
        <input v-model="username" type="text" class="form-control" autocomplete="username" placeholder="输入用户名">
      </label>
      <label class="form-field">
        <span class="form-label">密码</span>
        <input v-model="password" type="password" class="form-control" autocomplete="current-password" placeholder="输入密码">
      </label>

      <p v-if="errorMessage" class="form-error" role="alert">{{ errorMessage }}</p>
      <button class="primary-action" type="submit">进入 AI 面试工作台</button>
      <div class="auth-switch">还没有账号？ <RouterLink :to="{name: 'user-account-register-index'}">创建候选人账号</RouterLink></div>
    </form>
  </main>
</template>
