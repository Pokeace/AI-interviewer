<script setup>
import {ref} from "vue";
import {useUserStore} from "@/stores/user.js";
import {useRouter} from "vue-router";
import api from "@/js/http/api.js";

const username = ref('')
const password = ref('')
const passwordConfirmed = ref('')
const errorMessage = ref('')
const user = useUserStore()
const router = useRouter()

async function handleRegister() {
  errorMessage.value = ''
  if (!username.value.trim()) errorMessage.value = '用户名不能为空'
  else if (!password.value.trim()) errorMessage.value = '密码不能为空'
  else if (password.value.trim() !== passwordConfirmed.value.trim()) errorMessage.value = '两次输入的密码不一致'
  else {
    try {
      const res = await api.post('/api/user/account/register/', {username: username.value, password: password.value})
      if (res.data.result === 'success') {
        user.setAccessToken(res.data.access)
        user.setUserInfo(res.data)
        await router.push({name: 'homepage-index'})
      } else {
        errorMessage.value = res.data.result
      }
    } catch (err) {
      errorMessage.value = '注册服务暂时不可用，请稍后重试'
    }
  }
}
</script>

<template>
  <main class="auth-page page-wrap">
    <aside class="auth-brief">
      <span class="utility-type">Candidate onboarding / AI Interviewer</span>
      <h1 class="display-type">从一次真实追问，<br>开始准备面试。</h1>
      <p>创建候选人账号，配置专属 AI 面试官，也可以导入你收集的真实面经。</p>
      <ol class="auth-checkpoints">
        <li><b>01</b><span>为目标岗位建立面试场景</span></li>
        <li><b>02</b><span>上传 TXT、Markdown、PDF 或 Word 面经</span></li>
        <li><b>03</b><span>使用文字或语音完成连续问答</span></li>
      </ol>
    </aside>

    <form class="auth-card" @submit.prevent="handleRegister">
      <span class="eyebrow">Create account</span>
      <h2 class="display-type">建立候选人档案</h2>
      <p>无需复杂配置，注册后即可开始第一次模拟面试。</p>

      <label class="form-field">
        <span class="form-label">用户名</span>
        <input v-model="username" type="text" class="form-control" autocomplete="username" placeholder="设置用户名">
      </label>
      <label class="form-field">
        <span class="form-label">密码</span>
        <input v-model="password" type="password" class="form-control" autocomplete="new-password" placeholder="设置密码">
      </label>
      <label class="form-field">
        <span class="form-label">确认密码</span>
        <input v-model="passwordConfirmed" type="password" class="form-control" autocomplete="new-password" placeholder="再次输入密码">
      </label>

      <p v-if="errorMessage" class="form-error" role="alert">{{ errorMessage }}</p>
      <button class="primary-action" type="submit">创建账号并开始准备</button>
      <div class="auth-switch">已经有账号？ <RouterLink :to="{name: 'user-account-login-index'}">直接登录</RouterLink></div>
    </form>
  </main>
</template>
