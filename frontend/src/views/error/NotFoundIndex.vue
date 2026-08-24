<template>
  <main class="not-found page-wrap">
    <span class="utility-type">Error / 404</span>
    <strong class="display-type">404</strong>
    <h1 class="display-type">这个面试场景不存在</h1>
    <p>链接可能已失效，回到面试官广场重新选择一个岗位方向。</p>
    <RouterLink :to="{name: 'homepage-index'}" class="primary-action">返回面试官广场</RouterLink>
  </main>
</template>

<style scoped>
.not-found { display: flex; min-height: calc(100vh - 82px); flex-direction: column; align-items: center; justify-content: center; padding: 60px 0 110px; text-align: center; }
.not-found > span { color: #2457f5; font-size: 10px; }
.not-found > strong { color: #dce5ff; font-size: clamp(110px, 20vw, 240px); line-height: .8; }
.not-found h1 { margin: 24px 0 10px; font-size: 38px; }
.not-found p { margin: 0 0 24px; color: #667085; }
.not-found a { display: inline-flex; align-items: center; text-decoration: none; }
</style>
