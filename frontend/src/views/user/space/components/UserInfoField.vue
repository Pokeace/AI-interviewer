<script setup>
defineProps(['userProfile'])
</script>

<template>
  <section v-if="userProfile" class="profile-banner">
    <img :src="userProfile.photo" :alt="userProfile.username">
    <div class="profile-copy">
      <span class="utility-type">Candidate / Creator #{{ userProfile.user_id }}</span>
      <h1 class="display-type">{{ userProfile.username }}</h1>
      <p>{{ userProfile.profile }}</p>
    </div>
    <div class="profile-tag">
      <span></span>
      面试官配置工作区
    </div>
  </section>
</template>

<style scoped>
.profile-banner {
  position: relative;
  display: grid;
  grid-template-columns: 118px 1fr auto;
  align-items: center;
  gap: 24px;
  overflow: hidden;
  border-radius: 20px;
  color: white;
  background: #111827;
  padding: 30px;
  box-shadow: 0 22px 54px rgba(16, 24, 40, 0.16);
}

.profile-banner::after {
  position: absolute;
  top: -65px;
  right: 10%;
  width: 220px;
  height: 220px;
  border: 1px solid rgba(90, 214, 232, 0.14);
  border-radius: 50%;
  content: "";
  box-shadow: 0 0 0 34px rgba(90, 214, 232, 0.03), 0 0 0 68px rgba(90, 214, 232, 0.02);
}

.profile-banner > img {
  width: 118px;
  height: 118px;
  border: 3px solid rgba(255, 255, 255, 0.18);
  border-radius: 24px;
  object-fit: cover;
}

.profile-copy {
  position: relative;
  z-index: 1;
  min-width: 0;
}

.profile-copy > span {
  color: #5ad6e8;
  font-size: 9px;
}

.profile-copy h1 {
  overflow: hidden;
  margin: 10px 0 8px;
  font-size: clamp(32px, 4vw, 48px);
  line-height: 1;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.profile-copy p {
  display: -webkit-box;
  max-width: 580px;
  overflow: hidden;
  margin: 0;
  color: #cbd5e1;
  font-size: 13px;
  line-height: 1.7;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.profile-tag {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 9px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.05);
  padding: 11px 13px;
  font-size: 11px;
}

.profile-tag span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #5ad6e8;
}

@media (max-width: 700px) {
  .profile-banner {
    grid-template-columns: 84px 1fr;
    padding: 22px;
  }

  .profile-banner > img {
    width: 84px;
    height: 84px;
    border-radius: 19px;
  }

  .profile-tag {
    display: none;
  }
}
</style>
