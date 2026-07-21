/**
 * useBlurEffects.js
 * Canvas-based blur effects: Gaussian, Motion, Radial, Pixelate, Frosted Glass
 */
import { ref } from 'vue'

export function useBlurEffects() {
  const currentEffect = ref(null)
  const blurStrength = ref(0)
  const FADE_SPEED = 0.06
  const TARGET_STRENGTH = 1.0

  function applyEffect(ctx, video, width, height, effectName) {
    // Smooth transition
    if (effectName) {
      currentEffect.value = effectName
      blurStrength.value = Math.min(blurStrength.value + FADE_SPEED, TARGET_STRENGTH)
    } else {
      blurStrength.value = Math.max(blurStrength.value - FADE_SPEED, 0)
      if (blurStrength.value <= 0) currentEffect.value = null
    }

    // Draw video
    ctx.drawImage(video, 0, 0, width, height)

    const strength = blurStrength.value
    if (strength <= 0 || !currentEffect.value) return

    switch (currentEffect.value) {
      case 'gaussian': applyGaussianBlur(ctx, width, height, strength); break
      case 'motion': applyMotionBlur(ctx, video, width, height, strength); break
      case 'radial': applyRadialBlur(ctx, video, width, height, strength); break
      case 'pixelate': applyPixelate(ctx, video, width, height, strength); break
      case 'frosted': applyFrostedGlass(ctx, width, height, strength); break
    }
  }

  function applyGaussianBlur(ctx, width, height, strength) {
    const blur = Math.round(strength * 25)
    if (blur <= 0) return
    const tmp = document.createElement('canvas')
    tmp.width = width; tmp.height = height
    tmp.getContext('2d').drawImage(ctx.canvas, 0, 0)
    ctx.clearRect(0, 0, width, height)
    ctx.filter = `blur(${blur}px)`
    ctx.drawImage(tmp, 0, 0)
    ctx.filter = 'none'
  }

  function applyMotionBlur(ctx, video, width, height, strength) {
    const steps = Math.max(1, Math.round(strength * 8))
    const offset = strength * 20
    ctx.globalAlpha = 1.0 / (steps + 1)
    for (let i = 1; i <= steps; i++) {
      const dx = (i / steps) * offset
      ctx.drawImage(video, dx, 0, width, height)
      ctx.drawImage(video, -dx, 0, width, height)
    }
    ctx.globalAlpha = 1.0
  }

  function applyRadialBlur(ctx, video, width, height, strength) {
    const steps = Math.max(1, Math.round(strength * 6))
    const maxScale = 1 + strength * 0.08
    const cx = width / 2, cy = height / 2
    ctx.globalAlpha = 0.3
    for (let i = 1; i <= steps; i++) {
      const scale = 1 + (i / steps) * (maxScale - 1)
      ctx.save()
      ctx.translate(cx, cy)
      ctx.scale(scale, scale)
      ctx.translate(-cx, -cy)
      ctx.drawImage(video, 0, 0, width, height)
      ctx.restore()
    }
    ctx.globalAlpha = 1.0
  }

  function applyPixelate(ctx, video, width, height, strength) {
    const px = Math.max(2, Math.round(strength * 20))
    const tmp = document.createElement('canvas')
    const sw = Math.max(1, Math.floor(width / px))
    const sh = Math.max(1, Math.floor(height / px))
    tmp.width = sw; tmp.height = sh
    tmp.getContext('2d').drawImage(video, 0, 0, sw, sh)
    ctx.imageSmoothingEnabled = false
    ctx.clearRect(0, 0, width, height)
    ctx.drawImage(tmp, 0, 0, width, height)
    ctx.imageSmoothingEnabled = true
  }

  function applyFrostedGlass(ctx, width, height, strength) {
    const blur = Math.round(strength * 12)
    const tmp = document.createElement('canvas')
    tmp.width = width; tmp.height = height
    tmp.getContext('2d').drawImage(ctx.canvas, 0, 0)
    ctx.clearRect(0, 0, width, height)
    ctx.filter = `blur(${blur}px) brightness(1.05) saturate(1.2)`
    ctx.drawImage(tmp, 0, 0)
    ctx.filter = 'none'
  }

  return { currentEffect, blurStrength, applyEffect }
}
