<template>
  <div class="hud-overlay">
    <div class="hud-top glass">
      <div class="hud-title">
        <span class="title-icon">✨</span>
        <span class="title-text">AI Hand Gesture Studio</span>
        <span class="title-badge">WEB</span>
      </div>
      <div class="hud-gesture" v-if="gesture">
        <span class="gesture-emoji">{{ gesture.emoji }}</span>
        <div class="gesture-info">
          <span class="gesture-name">{{ gesture.name }}</span>
          <span class="gesture-effect">{{ gesture.effect.toUpperCase() }}</span>
        </div>
        <div class="strength-bar">
          <div class="strength-fill" :style="{ width: (blurStrength * 100) + '%' }"></div>
        </div>
        <span class="strength-label">{{ Math.round(blurStrength * 100) }}%</span>
      </div>
      <div class="hud-gesture hud-idle" v-else>
        <span class="idle-icon">👋</span>
        <span class="idle-text">Show your hand to start!</span>
      </div>
    </div>

    <transition name="guide">
      <div v-if="showGuide" class="hud-guide glass">
        <div class="guide-title">Gesture Guide</div>
        <div class="guide-items">
          <div v-for="g in gestures" :key="g.name" class="guide-item"
               :class="{ active: gesture && gesture.name === g.name }">
            <span class="guide-emoji">{{ g.emoji }}</span>
            <span class="guide-label">{{ g.name }}</span>
            <span class="guide-effect">{{ g.effect }}</span>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
const props = defineProps({
  gesture: { type: Object, default: null },
  blurStrength: { type: Number, default: 0 },
  showGuide: { type: Boolean, default: true }
})

const gestures = [
  { emoji: '✌️', name: 'Peace', effect: 'Gaussian' },
  { emoji: '✊', name: 'Salam Merdeka', effect: 'Merdeka' },
]
</script>

<style scoped>
.hud-overlay { position: absolute; inset: 0; z-index: 5; pointer-events: none; }

.hud-top {
  position: absolute; top: 12px; left: 12px; right: 12px;
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 16px; border-radius: var(--radius-md); pointer-events: auto;
}
.hud-title { display: flex; align-items: center; gap: 8px; }
.title-icon { font-size: 1.4rem; }
.title-text {
  font-size: 0.95rem; font-weight: 700;
  background: var(--accent-gradient);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}
.title-badge {
  font-size: 0.6rem; font-weight: 700; padding: 2px 6px;
  border-radius: 4px; background: var(--accent-primary);
  color: white; letter-spacing: 1px;
}

.hud-gesture { display: flex; align-items: center; gap: 10px; }
.gesture-emoji { font-size: 1.6rem; animation: float 2s ease-in-out infinite; }
.gesture-info { display: flex; flex-direction: column; }
.gesture-name { font-size: 0.85rem; font-weight: 600; }
.gesture-effect { font-size: 0.7rem; font-weight: 500; font-family: var(--font-mono); color: var(--accent-primary); }

.strength-bar {
  width: 80px; height: 6px;
  background: rgba(255,255,255,0.1); border-radius: 3px; overflow: hidden;
}
.strength-fill {
  height: 100%; background: var(--accent-gradient);
  border-radius: 3px; transition: width 0.15s ease;
}
.strength-label {
  font-size: 0.75rem; font-weight: 600;
  font-family: var(--font-mono); color: var(--accent-primary); min-width: 36px;
}

.hud-idle { gap: 8px; }
.idle-icon { font-size: 1.2rem; animation: float 2s ease-in-out infinite; }
.idle-text { font-size: 0.85rem; color: var(--text-secondary); }

.hud-guide {
  position: absolute; bottom: 12px; left: 12px;
  padding: 12px 16px; border-radius: var(--radius-md);
  pointer-events: auto; min-width: 200px;
}
.guide-title {
  font-size: 0.75rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 1.5px; color: var(--text-muted); margin-bottom: 10px;
}
.guide-items { display: flex; flex-direction: column; gap: 6px; }
.guide-item {
  display: flex; align-items: center; gap: 8px;
  padding: 4px 8px; border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
}
.guide-item.active { background: rgba(168, 85, 247, 0.15); }
.guide-emoji { font-size: 1.1rem; width: 28px; text-align: center; }
.guide-label { font-size: 0.8rem; font-weight: 500; flex: 1; }
.guide-effect { font-size: 0.7rem; font-family: var(--font-mono); color: var(--text-secondary); }

.guide-enter-active, .guide-leave-active { transition: all 0.3s ease; }
.guide-enter-from, .guide-leave-to { opacity: 0; transform: translateY(10px); }

@media (max-width: 640px) {
  .hud-top { flex-direction: column; gap: 8px; align-items: flex-start; }
  .guide-effect { display: none; }
}
</style>
