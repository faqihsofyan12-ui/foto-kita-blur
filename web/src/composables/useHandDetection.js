/**
 * useHandDetection.js
 * Composable for MediaPipe hand gesture detection via webcam.
 * Uses MediaPipe loaded from CDN (window.Hands, window.Camera).
 */
import { ref, onUnmounted } from 'vue'

// Gesture detection helpers
function fingerUp(tip, pip, landmarks) {
  return landmarks[tip].y < landmarks[pip].y
}

function thumbUpCheck(landmarks) {
  return landmarks[4].y < landmarks[3].y && landmarks[4].y < landmarks[2].y
}

function isPeace(landmarks) {
  return fingerUp(8, 6, landmarks) && fingerUp(12, 10, landmarks)
    && !fingerUp(16, 14, landmarks) && !fingerUp(20, 18, landmarks)
}

function isThumbsUp(landmarks) {
  return thumbUpCheck(landmarks) && !fingerUp(8, 6, landmarks)
    && !fingerUp(12, 10, landmarks) && !fingerUp(16, 14, landmarks)
    && !fingerUp(20, 18, landmarks)
}

function isOpenPalm(landmarks) {
  return thumbUpCheck(landmarks) && fingerUp(8, 6, landmarks)
    && fingerUp(12, 10, landmarks) && fingerUp(16, 14, landmarks)
    && fingerUp(20, 18, landmarks)
}

function isFist(landmarks) {
  const dist = (p1, p2) => Math.hypot(p1.x - p2.x, p1.y - p2.y)
  const wrist = landmarks[0]
  // Ignore hand if wrist is holding phone at bottom edge of screen (> 86% height)
  if (wrist.y > 0.86) return false
  
  const indexCurled = !fingerUp(8, 6, landmarks) || dist(landmarks[8], wrist) <= dist(landmarks[6], wrist) * 1.15
  const middleCurled = !fingerUp(12, 10, landmarks) || dist(landmarks[12], wrist) <= dist(landmarks[10], wrist) * 1.15
  const ringCurled = !fingerUp(16, 14, landmarks) || dist(landmarks[16], wrist) <= dist(landmarks[14], wrist) * 1.15
  const pinkyCurled = !fingerUp(20, 18, landmarks) || dist(landmarks[20], wrist) <= dist(landmarks[18], wrist) * 1.15
  
  return indexCurled && middleCurled && ringCurled && pinkyCurled && !isPeace(landmarks)
}

function isOkSign(landmarks) {
  const dist = Math.sqrt(
    Math.pow(landmarks[4].x - landmarks[8].x, 2) +
    Math.pow(landmarks[4].y - landmarks[8].y, 2)
  )
  return dist < 0.06 && fingerUp(12, 10, landmarks)
    && fingerUp(16, 14, landmarks) && fingerUp(20, 18, landmarks)
}

function detectGesture(landmarks) {
  if (isPeace(landmarks)) return { name: 'Peace', emoji: '✌️', effect: 'gaussian' }
  if (isFist(landmarks)) return { name: 'Salam Merdeka', emoji: '✊', effect: 'merdeka' }
  return null
}

export function useHandDetection() {
  const currentGesture = ref(null)
  const isLoading = ref(true)
  const errorMessage = ref(null)
  const handLandmarks = ref(null)
  const isActive = ref(false)

  let hands = null
  let camera = null

  async function initialize(video) {
    isLoading.value = true
    errorMessage.value = null

    try {
      // Use MediaPipe from CDN (loaded as global window objects)
      const HandsClass = window.Hands
      const CameraClass = window.Camera

      if (!HandsClass || !CameraClass) {
        throw new Error('MediaPipe not loaded. Please check your internet connection and refresh.')
      }

      hands = new HandsClass({
        locateFile: (file) => {
          return `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`
        }
      })

      hands.setOptions({
        maxNumHands: 1,
        modelComplexity: 1,
        minDetectionConfidence: 0.65,
        minTrackingConfidence: 0.55
      })

      hands.onResults((results) => {
        if (results.multiHandLandmarks && results.multiHandLandmarks.length > 0) {
          // Sort by highest hand on screen (smallest y at middle knuckle index 9) so active raised hand always wins over phone-holding hand
          const sortedHands = [...results.multiHandLandmarks].sort((a, b) => a[9].y - b[9].y)
          const activeHand = sortedHands[0]
          handLandmarks.value = [activeHand]
          const gesture = detectGesture(activeHand)
          if (gesture) {
            currentGesture.value = gesture
          } else {
            currentGesture.value = null
          }
        } else {
          handLandmarks.value = null
          currentGesture.value = null
        }
      })

      camera = new CameraClass(video, {
        onFrame: async () => {
          if (hands && isActive.value) {
            await hands.send({ image: video })
          }
        },
        width: 1280,
        height: 720
      })

      await camera.start()
      isActive.value = true
      isLoading.value = false
    } catch (err) {
      console.error('Hand detection init error:', err)
      errorMessage.value = err.message || 'Failed to initialize hand detection'
      isLoading.value = false
    }
  }

  function stop() {
    isActive.value = false
    if (camera) {
      camera.stop()
      camera = null
    }
    if (hands) {
      hands.close()
      hands = null
    }
  }

  onUnmounted(() => { stop() })

  return {
    currentGesture, isLoading, errorMessage,
    handLandmarks, isActive, initialize, stop
  }
}
