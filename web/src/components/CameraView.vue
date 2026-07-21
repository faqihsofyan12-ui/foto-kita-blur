<template>
  <div class="camera-container">
    <!-- Loading -->
    <div v-if="isLoading" class="camera-loading">
      <div class="loading-spinner"></div>
      <p class="loading-text">Initializing camera & AI...</p>
      <p class="loading-sub">Allow camera access when prompted</p>
    </div>

    <!-- Error -->
    <div v-if="errorMessage" class="camera-error">
      <div class="error-icon">⚠️</div>
      <p class="error-text">{{ errorMessage }}</p>
      <button class="retry-btn" @click="startCamera">Retry</button>
    </div>

    <!-- Video (hidden source) -->
    <video ref="videoRef" class="camera-video" playsinline autoplay muted></video>

    <!-- Canvas (visible output) -->
    <canvas ref="canvasRef" class="camera-canvas"></canvas>

    <!-- Hand skeleton overlay -->
    <canvas v-if="showSkeleton" ref="skeletonRef" class="skeleton-canvas"></canvas>

    <!-- Fist red overlay -->
    <transition name="red-flash">
      <div v-if="isFistActive" class="fist-red-overlay"></div>
    </transition>

    <!-- Gesture text overlay -->
    <transition name="text-pop">
      <div v-if="overlayText" :key="overlayText" class="gesture-text-overlay"
           :class="gestureTextClass">
        {{ overlayText }}
      </div>
    </transition>

    <!-- Screenshot flash -->
    <transition name="flash">
      <div v-if="showFlash" class="screenshot-flash"></div>
    </transition>

    <!-- Screenshot toast -->
    <transition name="toast">
      <div v-if="showToast" class="screenshot-toast">
        <span>📸</span> Screenshot saved!
      </div>
    </transition>

    <!-- Audio elements for meme sounds -->
    <audio ref="peaceAudioRef" src="/peace.mp3" loop preload="auto"></audio>
    <audio ref="jokowiAudioRef" src="/jokowi.mp3" loop preload="auto"></audio>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useHandDetection } from '../composables/useHandDetection.js'
import { useBlurEffects } from '../composables/useBlurEffects.js'

const props = defineProps({
  showSkeleton: { type: Boolean, default: true },
  manualEffect: { type: String, default: null },
  musicEnabled: { type: Boolean, default: true }
})

const emit = defineEmits(['gesture-change', 'screenshot-taken'])

const videoRef = ref(null)
const canvasRef = ref(null)
const skeletonRef = ref(null)
const peaceAudioRef = ref(null)
const jokowiAudioRef = ref(null)
const currentPlayingSound = ref(null)
const showFlash = ref(false)
const showToast = ref(false)
const peaceDuration = ref(0)
const peaceStartTime = ref(null)
const isFistActive = ref(false)
const musicStarted = ref(false)

const {
  currentGesture, isLoading, errorMessage,
  handLandmarks, initialize, stop: stopDetection
} = useHandDetection()

const { currentEffect, blurStrength, applyEffect } = useBlurEffects()

// Compute overlay text based on gesture
const overlayText = computed(() => {
  const gesture = currentGesture.value
  const manual = props.manualEffect

  if (manual === 'merdeka' || manual === 'jokowi' || (gesture && (gesture.effect === 'merdeka' || gesture.effect === 'jokowi'))) return 'HIDUP JOKOWI !!!'
  if (manual === 'gaussian' || (gesture && gesture.effect === 'gaussian')) {
    return peaceDuration.value < 1.5 ? 'Foto kita' : 'Foto kita blur'
  }
  return null
})

const gestureTextClass = computed(() => {
  const gesture = currentGesture.value
  const manual = props.manualEffect
  if (manual === 'merdeka' || manual === 'jokowi' || (gesture && (gesture.effect === 'merdeka' || gesture.effect === 'jokowi'))) return 'text-jokowi'
  if (manual === 'gaussian' || (gesture && gesture.effect === 'gaussian')) return 'text-peace'
  return ''
})

let rafId = null

function renderLoop() {
  const video = videoRef.value
  const canvas = canvasRef.value
  if (!video || !canvas || video.readyState < 2) {
    rafId = requestAnimationFrame(renderLoop)
    return
  }

  const ctx = canvas.getContext('2d')
  const w = canvas.width
  const h = canvas.height

  // Determine effect
  let effectName = props.manualEffect
    || (currentGesture.value ? currentGesture.value.effect : null)

  // Map merdeka/jokowi to special handling
  if (effectName === 'merdeka' || effectName === 'jokowi') {
    isFistActive.value = true
    effectName = 'gaussian' // use gaussian as base for merdeka
  } else {
    isFistActive.value = false
  }

  applyEffect(ctx, video, w, h, effectName)

  // Track peace duration
  const gesture = currentGesture.value
  if ((gesture && gesture.effect === 'gaussian') || props.manualEffect === 'gaussian') {
    if (peaceStartTime.value === null) peaceStartTime.value = Date.now()
    peaceDuration.value = (Date.now() - peaceStartTime.value) / 1000
  } else {
    peaceStartTime.value = null
    peaceDuration.value = 0
  }

  // Draw skeleton
  if (props.showSkeleton && handLandmarks.value && skeletonRef.value) {
    drawSkeleton(skeletonRef.value, handLandmarks.value, w, h)
  } else if (skeletonRef.value) {
    skeletonRef.value.getContext('2d').clearRect(0, 0, w, h)
  }

  rafId = requestAnimationFrame(renderLoop)
}

function drawSkeleton(skelCanvas, landmarks, w, h) {
  const ctx = skelCanvas.getContext('2d')
  ctx.clearRect(0, 0, w, h)
  const conns = [
    [0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],
    [5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],
    [13,17],[17,18],[18,19],[19,20],[0,17]
  ]
  for (const hand of landmarks) {
    ctx.strokeStyle = 'rgba(168, 85, 247, 0.7)'
    ctx.lineWidth = 2
    for (const [a, b] of conns) {
      ctx.beginPath()
      ctx.moveTo(hand[a].x * w, hand[a].y * h)
      ctx.lineTo(hand[b].x * w, hand[b].y * h)
      ctx.stroke()
    }
    for (const pt of hand) {
      ctx.beginPath()
      ctx.arc(pt.x * w, pt.y * h, 4, 0, Math.PI * 2)
      ctx.fillStyle = 'rgba(100, 255, 180, 0.9)'
      ctx.fill()
      ctx.strokeStyle = 'rgba(168, 85, 247, 0.9)'
      ctx.lineWidth = 1.5
      ctx.stroke()
    }
  }
}

async function startCamera() {
  if (!videoRef.value) return
  const canvas = canvasRef.value
  canvas.width = 1280
  canvas.height = 720
  if (skeletonRef.value) {
    skeletonRef.value.width = 1280
    skeletonRef.value.height = 720
  }
  await initialize(videoRef.value)
  rafId = requestAnimationFrame(renderLoop)
}

function updateAudioTrack(track) {
  if (!props.musicEnabled || !musicStarted.value) {
    if (peaceAudioRef.value) peaceAudioRef.value.pause()
    if (jokowiAudioRef.value) jokowiAudioRef.value.pause()
    currentPlayingSound.value = null
    return
  }

  if (track === 'peace') {
    if (jokowiAudioRef.value) jokowiAudioRef.value.pause()
    if (peaceAudioRef.value && peaceAudioRef.value.paused) {
      if (currentPlayingSound.value !== 'peace') peaceAudioRef.value.currentTime = 0
      peaceAudioRef.value.volume = 0.6
      peaceAudioRef.value.play().catch(() => {})
    }
    currentPlayingSound.value = 'peace'
  } else if (track === 'jokowi') {
    if (peaceAudioRef.value) peaceAudioRef.value.pause()
    if (jokowiAudioRef.value && jokowiAudioRef.value.paused) {
      if (currentPlayingSound.value !== 'jokowi') jokowiAudioRef.value.currentTime = 0
      jokowiAudioRef.value.volume = 0.7
      jokowiAudioRef.value.play().catch(() => {})
    }
    currentPlayingSound.value = 'jokowi'
  } else {
    if (peaceAudioRef.value) peaceAudioRef.value.pause()
    if (jokowiAudioRef.value) jokowiAudioRef.value.pause()
    currentPlayingSound.value = null
  }
}

function checkAndPlaySound() {
  const manual = props.manualEffect
  const gesture = currentGesture.value

  if (manual === 'merdeka' || manual === 'jokowi' || (gesture && (gesture.effect === 'merdeka' || gesture.effect === 'jokowi')) || (gesture && gesture.name === 'Salam Merdeka')) {
    updateAudioTrack('jokowi')
  } else if (manual === 'gaussian' || (gesture && gesture.effect === 'gaussian') || (gesture && gesture.name === 'Peace')) {
    updateAudioTrack('peace')
  } else {
    updateAudioTrack(null)
  }
}

function toggleMusic() {
  musicStarted.value = !musicStarted.value
  checkAndPlaySound()
}

function takeScreenshot() {
  const canvas = canvasRef.value
  if (!canvas) return
  showFlash.value = true
  setTimeout(() => { showFlash.value = false }, 300)
  const link = document.createElement('a')
  const ts = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19)
  link.download = `peace-blur-${ts}.png`
  link.href = canvas.toDataURL('image/png')
  link.click()
  showToast.value = true
  setTimeout(() => { showToast.value = false }, 2500)
  emit('screenshot-taken')
}

watch([currentGesture, () => props.manualEffect, () => props.musicEnabled], ([g]) => {
  if (g) emit('gesture-change', g)
  // Enable music automatically on first gesture detection
  if (g && !musicStarted.value && props.musicEnabled) {
    musicStarted.value = true
  }
  checkAndPlaySound()
})

onMounted(() => {
  startCamera()
  musicStarted.value = true
})
onUnmounted(() => {
  if (rafId) cancelAnimationFrame(rafId)
  stopDetection()
  if (peaceAudioRef.value) peaceAudioRef.value.pause()
  if (jokowiAudioRef.value) jokowiAudioRef.value.pause()
})

defineExpose({ takeScreenshot, blurStrength, currentEffect, toggleMusic, musicStarted })
</script>

<style scoped>
.camera-container {
  position: relative;
  width: 100%; height: 100%;
  border-radius: var(--radius-lg);
  overflow: hidden;
  background: #000;
}
.camera-video {
  position: absolute; top: 0; left: 0;
  width: 100%; height: 100%;
  object-fit: cover; opacity: 0; pointer-events: none;
}
.camera-canvas, .skeleton-canvas {
  position: absolute; top: 0; left: 0;
  width: 100%; height: 100%;
  object-fit: cover;
}
.skeleton-canvas { z-index: 2; pointer-events: none; }

/* Loading */
.camera-loading {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  z-index: 10; background: rgba(10, 10, 26, 0.95);
}
.loading-spinner {
  width: 48px; height: 48px;
  border: 3px solid var(--text-muted);
  border-top-color: var(--accent-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}
.loading-text { font-size: 1.1rem; font-weight: 600; }
.loading-sub { font-size: 0.85rem; color: var(--text-secondary); margin-top: 6px; }

/* Error */
.camera-error {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  z-index: 10; background: rgba(10, 10, 26, 0.95);
}
.error-icon { font-size: 3rem; margin-bottom: 12px; }
.error-text { font-size: 1rem; color: var(--danger); margin-bottom: 16px; text-align: center; padding: 0 20px; }
.retry-btn {
  padding: 10px 28px; border: none; border-radius: var(--radius-sm);
  background: var(--accent-gradient); color: white;
  font-weight: 600; cursor: pointer;
}

/* Fist red overlay */
.fist-red-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(135deg, rgba(255, 30, 45, 0.45), rgba(255, 65, 50, 0.45));
  z-index: 3; pointer-events: none;
  mix-blend-mode: normal;
  box-shadow: inset 0 0 120px rgba(255, 0, 0, 0.65);
}
.red-flash-enter-active { transition: opacity 0.3s ease; }
.red-flash-leave-active { transition: opacity 0.5s ease; }
.red-flash-enter-from, .red-flash-leave-to { opacity: 0; }

/* Gesture text overlay */
.gesture-text-overlay {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: clamp(2.2rem, 6vw, 4.5rem);
  letter-spacing: -0.02em;
  z-index: 4; pointer-events: none;
  text-align: center;
  line-height: 1.2;
  text-shadow:
    3px 3px 0 rgba(0,0,0,0.8),
    -2px -2px 0 rgba(0,0,0,0.8),
    2px -2px 0 rgba(0,0,0,0.8),
    -2px 2px 0 rgba(0,0,0,0.8),
    0 0 20px rgba(0,0,0,0.5);
}

.text-peace { color: #ffffff; }
.text-jokowi {
  color: #ffffff;
  text-shadow:
    3px 3px 0 #d40028,
    -3px -3px 0 #d40028,
    3px -3px 0 #d40028,
    -3px 3px 0 #d40028,
    0 0 35px rgba(255, 0, 40, 0.9);
  animation: jokowi-pulse 0.5s ease-in-out infinite alternate;
}
.text-thumbsup { color: #00ffc8; }
.text-palm { color: #ffc800; }
.text-ok { color: #c896ff; }

@keyframes jokowi-pulse {
  from { transform: translate(-50%, -50%) scale(1); }
  to { transform: translate(-50%, -50%) scale(1.05); }
}

.text-pop-enter-active { transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.text-pop-leave-active { transition: all 0.2s ease; }
.text-pop-enter-from { opacity: 0; transform: translate(-50%, -50%) scale(0.5); }
.text-pop-leave-to { opacity: 0; transform: translate(-50%, -50%) scale(1.1); }

/* Screenshot flash */
.screenshot-flash {
  position: absolute; inset: 0;
  background: white; z-index: 20; pointer-events: none;
}
.flash-enter-active { transition: opacity 0.05s ease; }
.flash-leave-active { transition: opacity 0.3s ease; }
.flash-enter-from, .flash-leave-to { opacity: 0; }

/* Screenshot toast */
.screenshot-toast {
  position: absolute; bottom: 24px; left: 50%;
  transform: translateX(-50%);
  padding: 12px 24px;
  background: rgba(16, 185, 129, 0.9);
  backdrop-filter: blur(10px);
  border-radius: var(--radius-md);
  color: white; font-weight: 600; z-index: 15;
  display: flex; align-items: center; gap: 8px;
}
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from { opacity: 0; transform: translateX(-50%) translateY(20px); }
.toast-leave-to { opacity: 0; transform: translateX(-50%) translateY(-10px); }

@media (max-width: 640px) {
  .gesture-text-overlay { font-size: 2rem; }
}
</style>
