<script setup>
import {computed, nextTick, ref, useTemplateRef} from "vue";
import InputField from "@/components/character/chat_field/input_field/InputField.vue";
import CharacterPhotoField from "@/components/character/chat_field/character_photo_field/CharacterPhotoField.vue";
import ChatHistory from "@/components/character/chat_field/chat_history/ChatHistory.vue";

const props = defineProps(['friend'])
const modalRef = useTemplateRef('modal-ref')
const inputRef = useTemplateRef('input-ref')
const chatHistoryRef = useTemplateRef('chat-history-ref')
const history = ref([])

async function showModal() {
  modalRef.value.showModal()
  await nextTick()
  inputRef.value.focus()
}

const sceneStyle = computed(() => props.friend ? {
  backgroundImage: `url(${props.friend.character.background_image})`,
} : {})

function handlePushBackMessage(msg) {
  history.value.push(msg)
  chatHistoryRef.value.scrollToBottom()
}

function handleAddToLastMessage(delta) {
  history.value.at(-1).content += delta
  chatHistoryRef.value.scrollToBottom()
}

function handlePushFrontMessage(msg) {
  history.value.unshift(msg)
}

function handleClose() {
  inputRef.value?.close()
}

defineExpose({showModal})
</script>

<template>
  <dialog ref="modal-ref" class="modal interview-modal" @close="handleClose">
    <div v-if="friend" class="interview-console">
      <button @click="modalRef.close()" class="close-console" aria-label="结束并关闭本轮面试">✕</button>

      <aside class="interview-scene" :style="sceneStyle">
        <div class="scene-overlay"></div>
        <div class="scene-content">
          <div class="session-meta utility-type">
            <span>Mock interview</span>
            <span class="live-state"><i></i> Live</span>
          </div>

          <CharacterPhotoField :character="friend.character" />

          <div class="scene-summary">
            <span class="eyebrow">Interview briefing</span>
            <h2 class="display-type">聚焦经历，<br>完成一场真实追问。</h2>
            <p>面试官会根据岗位设定与面经逐步追问。请像真实面试一样，清晰说明背景、行动和结果。</p>
          </div>

          <ol class="phase-track">
            <li class="active"><b>01</b><span>背景校准</span></li>
            <li><b>02</b><span>能力追问</span></li>
            <li><b>03</b><span>复盘反馈</span></li>
          </ol>
        </div>
      </aside>

      <section class="conversation-panel">
        <header class="conversation-head">
          <div>
            <span class="utility-type">AI Interview Room / 01</span>
            <h3 class="display-type">实时问答记录</h3>
          </div>
          <div class="secure-note"><span>●</span> 本轮回答仅用于模拟训练</div>
        </header>

        <ChatHistory
          ref="chat-history-ref"
          :history="history"
          :friendId="friend.id"
          :character="friend.character"
          @pushFrontMessage="handlePushFrontMessage"
        />
        <InputField
          ref="input-ref"
          :friendId="friend.id"
          @pushBackMessage="handlePushBackMessage"
          @addToLastMessage="handleAddToLastMessage"
        />
      </section>
    </div>
    <form method="dialog" class="modal-backdrop"><button>关闭</button></form>
  </dialog>
</template>

<style scoped>
.interview-modal { padding: 22px; }

.interview-console {
  position: relative;
  display: grid;
  width: min(1080px, calc(100vw - 44px));
  height: min(720px, calc(100vh - 44px));
  min-height: 560px;
  grid-template-columns: minmax(300px, 0.82fr) minmax(440px, 1.18fr);
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.16);
  border-radius: 24px;
  background: white;
  box-shadow: 0 36px 90px rgba(9, 18, 38, 0.32);
}

.close-console {
  position: absolute;
  z-index: 8;
  top: 16px;
  right: 16px;
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border: 1px solid #dce3ee;
  border-radius: 10px;
  color: #667085;
  background: rgba(255, 255, 255, 0.92);
  cursor: pointer;
}

.interview-scene {
  position: relative;
  min-width: 0;
  overflow: hidden;
  color: white;
  background-color: #101a34;
  background-position: center;
  background-size: cover;
}

.scene-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(7, 14, 31, 0.42), rgba(7, 14, 31, 0.9)), linear-gradient(110deg, rgba(36, 87, 245, 0.28), transparent 55%);
}

.scene-content {
  position: relative;
  z-index: 1;
  display: flex;
  height: 100%;
  flex-direction: column;
  padding: 25px 28px 28px;
}

.session-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 9px;
}

.live-state {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  border: 1px solid rgba(255, 255, 255, 0.22);
  border-radius: 7px;
  padding: 6px 8px;
  background: rgba(10, 18, 37, 0.34);
}

.live-state i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #5ad6e8;
  box-shadow: 0 0 0 4px rgba(90, 214, 232, 0.15);
}

.scene-summary { margin-top: auto; }
.scene-summary .eyebrow { color: #8ce7f3; }
.scene-summary h2 { margin: 18px 0 13px; font-size: clamp(31px, 3.1vw, 47px); line-height: 1.04; }
.scene-summary p { max-width: 390px; margin: 0; color: rgba(255, 255, 255, 0.7); font-size: 13px; line-height: 1.75; }

.phase-track {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  margin: 28px 0 0;
  padding: 0;
  list-style: none;
}

.phase-track li {
  position: relative;
  display: grid;
  gap: 6px;
  border-top: 1px solid rgba(255, 255, 255, 0.24);
  padding-top: 11px;
  color: rgba(255, 255, 255, 0.45);
  font-size: 10px;
}

.phase-track li::before {
  position: absolute;
  top: -3px;
  left: 0;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  content: "";
  background: rgba(255, 255, 255, 0.36);
}

.phase-track li.active { color: white; border-color: #5ad6e8; }
.phase-track li.active::before { background: #5ad6e8; box-shadow: 0 0 0 4px rgba(90, 214, 232, 0.15); }
.phase-track b { font: 700 9px/1 Consolas, monospace; }

.conversation-panel {
  display: flex;
  min-width: 0;
  min-height: 0;
  flex-direction: column;
  background: #fbfcfe;
}

.conversation-head {
  display: flex;
  min-height: 86px;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  border-bottom: 1px solid #e5eaf2;
  padding: 18px 66px 16px 26px;
  background: white;
}

.conversation-head .utility-type { color: #2457f5; font-size: 8px; }
.conversation-head h3 { margin: 5px 0 0; font-size: 23px; }
.secure-note { color: #667085; font-size: 10px; white-space: nowrap; }
.secure-note span { color: #15a675; }

@media (max-width: 780px) {
  .interview-modal { padding: 10px; }
  .interview-console {
    width: calc(100vw - 20px);
    height: calc(100vh - 20px);
    min-height: 0;
    grid-template-columns: 1fr;
    grid-template-rows: 200px minmax(0, 1fr);
    border-radius: 18px;
  }
  .scene-content { padding: 20px; }
  .scene-summary { display: none; }
  .phase-track { margin-top: auto; }
  .conversation-head { min-height: 72px; padding: 14px 58px 12px 18px; }
  .secure-note { display: none; }
}
</style>
