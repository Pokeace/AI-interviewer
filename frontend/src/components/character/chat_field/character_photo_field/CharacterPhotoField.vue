<script setup>
defineProps(['character'])
</script>

<template>
  <div class="interviewer-identity">
    <img :src="character.photo" :alt="character.name">
    <div>
      <span class="utility-type">Your interviewer</span>
      <strong>{{ character.name }}</strong>
    </div>
  </div>
</template>

<style scoped>
.interviewer-identity { display: flex; align-items: center; gap: 12px; margin-top: 32px; }
.interviewer-identity img { width: 54px; height: 54px; border: 2px solid rgba(255, 255, 255, 0.6); border-radius: 15px; object-fit: cover; box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28); }
.interviewer-identity div { display: grid; gap: 4px; }
.interviewer-identity span { color: #8ce7f3; font-size: 8px; }
.interviewer-identity strong { max-width: 240px; overflow: hidden; font-size: 16px; text-overflow: ellipsis; white-space: nowrap; }
@media (max-width: 780px) { .interviewer-identity { margin-top: 22px; } }
</style>
