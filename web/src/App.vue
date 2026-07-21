<template>
  <div class="app">
    <div class="bg-pattern"></div>
    <div class="viewport">
      <CameraView
        ref="cameraRef"
        :showSkeleton="showSkeleton"
        :manualEffect="manualEffect"
        @gesture-change="onGestureChange"
        @screenshot-taken="screenshotCount++"
      />
      <GestureHUD
        :gesture="currentGesture"
        :blurStrength="blurStrength"
        :showGuide="showGuide"
      />
      <ControlPanel
        v-model:showSkeleton="showSkeleton"
        v-model:showGuide="showGuide"
        v-model:manualEffect="manualEffect"
        @take-screenshot="takeScreenshot"
      />
    </div>
    <div class="status-bar glass">
      <div class="status-left">
        <span class="status-dot" :class="{ active: isConnected }"></span>
        <span class="status-text">{{ isConnected ? 'Camera Active' : 'Connecting...' }}</span>
      </div>
      <div class="status-center">
        <span class="credit">
          ✨ AI Hand Gesture Studio &bull; by <a href="https://github.com/faqihsofyan12-ui" target="_blank">Faqih Sofyan</a>
        </span>
      </div>
      <div class="status-right">
        <span class="screenshot-count" v-if="screenshotCount > 0">📸 {{ screenshotCount }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import CameraView from './components/CameraView.vue'
import GestureHUD from './components/GestureHUD.vue'
import ControlPanel from './components/ControlPanel.vue'

const cameraRef = ref(null)
const currentGesture = ref(null)
const showSkeleton = ref(true)
const showGuide = ref(true)
const manualEffect = ref(null)
const screenshotCount = ref(0)
const isConnected = ref(false)

const blurStrength = computed(() => cameraRef.value?.blurStrength?.value ?? 0)

function onGestureChange(gesture) {
  currentGesture.value = gesture
  if (!isConnected.value) isConnected.value = true
}

function takeScreenshot() {
  cameraRef.value?.takeScreenshot()
}

function handleKeydown(e) {
  switch (e.key.toLowerCase()) {
    case 's':
      if (!e.ctrlKey && !e.metaKey) { e.preventDefault(); takeScreenshot() }
      break
    case 'h': showSkeleton.value = !showSkeleton.value; break
    case 'g': showGuide.value = !showGuide.value; break
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
  setTimeout(() => { isConnected.value = true }, 3000)
})
onUnmounted(() => window.removeEventListener('keydown', handleKeydown))
</script>

<style scoped>
.app {
  width: 100%; height: 100vh;
  display: flex; flex-direction: column;
  padding: 12px; gap: 8px;
}
.viewport {
  flex: 1; position: relative;
  border-radius: var(--radius-lg); overflow: hidden;
  box-shadow:
    0 0 0 1px var(--border-glass),
    0 8px 32px rgba(0,0,0,0.4),
    0 0 60px rgba(168,85,247,0.08);
}
.status-bar {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 16px; border-radius: var(--radius-sm); font-size: 0.78rem;
}
.status-left { display: flex; align-items: center; gap: 8px; }
.status-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--danger); transition: background var(--transition-normal);
}
.status-dot.active {
  background: var(--success);
  box-shadow: 0 0 8px rgba(16,185,129,0.5);
  animation: pulse-glow 2s ease-in-out infinite;
}
.status-text { color: var(--text-secondary); font-weight: 500; }
.credit { color: var(--text-muted); font-size: 0.72rem; }
.credit a { color: var(--accent-primary); text-decoration: none; font-weight: 600; }
.credit a:hover { text-decoration: underline; }
.screenshot-count { font-family: var(--font-mono); font-weight: 600; color: var(--accent-primary); }

@media (max-width: 640px) {
  .app { padding: 6px; gap: 4px; }
  .status-center { display: none; }
}
</style>
