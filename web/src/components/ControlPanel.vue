<template>
  <div class="control-panel glass">
    <div class="panel-header">
      <h3 class="panel-title">⚙️ Controls</h3>
      <button class="panel-toggle" @click="collapsed = !collapsed">{{ collapsed ? '▲' : '▼' }}</button>
    </div>
    <transition name="collapse">
      <div v-if="!collapsed" class="panel-body">
        <div class="control-row">
          <label class="control-label">🦴 Hand Skeleton</label>
          <button class="toggle-btn" :class="{ active: showSkeleton }"
                  @click="$emit('update:showSkeleton', !showSkeleton)">{{ showSkeleton ? 'ON' : 'OFF' }}</button>
        </div>
        <div class="control-row">
          <label class="control-label">📋 Gesture Guide</label>
          <button class="toggle-btn" :class="{ active: showGuide }"
                  @click="$emit('update:showGuide', !showGuide)">{{ showGuide ? 'ON' : 'OFF' }}</button>
        </div>
        <div class="control-row">
          <label class="control-label">🎵 Music</label>
          <button class="toggle-btn" :class="{ active: musicEnabled }"
                  @click="$emit('update:musicEnabled', !musicEnabled)">{{ musicEnabled ? 'ON' : 'OFF' }}</button>
        </div>
        <div class="divider"></div>
        <div class="control-section">
          <label class="section-label">🎨 Manual Effect</label>
          <div class="effect-grid">
            <button v-for="effect in effects" :key="effect.value" class="effect-btn"
                    :class="{ active: manualEffect === effect.value }" @click="toggleEffect(effect.value)">
              <span class="effect-emoji">{{ effect.emoji }}</span>
              <span class="effect-name">{{ effect.label }}</span>
            </button>
          </div>
        </div>
        <div class="divider"></div>
        <button class="screenshot-btn" @click="$emit('take-screenshot')">
          <span>📸</span> Take Screenshot
        </button>
        <div class="shortcuts">
          <span class="shortcut-label">Shortcuts:</span>
          <kbd>S</kbd> Screenshot <kbd>H</kbd> Skeleton <kbd>G</kbd> Guide <kbd>M</kbd> Music
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  showSkeleton: Boolean,
  showGuide: Boolean,
  musicEnabled: Boolean,
  manualEffect: { type: String, default: null }
})

const emit = defineEmits(['update:showSkeleton', 'update:showGuide', 'update:musicEnabled', 'update:manualEffect', 'take-screenshot'])
const collapsed = ref(false)

const effects = [
  { value: 'gaussian', label: 'Blur', emoji: '✌️' },
  { value: 'merdeka', label: 'Merdeka', emoji: '✊' },
]

function toggleEffect(value) {
  emit('update:manualEffect', props.manualEffect === value ? null : value)
}
</script>

<style scoped>
.control-panel {
  position: absolute; bottom: 12px; right: 12px;
  width: 240px; border-radius: var(--radius-md); z-index: 10; overflow: hidden;
}
.panel-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 14px; border-bottom: 1px solid var(--border-glass);
}
.panel-title { font-size: 0.85rem; font-weight: 700; }
.panel-toggle {
  background: none; border: none; color: var(--text-secondary);
  cursor: pointer; font-size: 0.8rem; padding: 2px 6px;
  border-radius: 4px; transition: background var(--transition-fast);
}
.panel-toggle:hover { background: rgba(255,255,255,0.1); }
.panel-body { padding: 12px 14px; display: flex; flex-direction: column; gap: 10px; }

.control-row { display: flex; align-items: center; justify-content: space-between; }
.control-label { font-size: 0.8rem; color: var(--text-secondary); }
.toggle-btn {
  padding: 4px 12px; border: 1px solid var(--border-glass); border-radius: var(--radius-sm);
  background: transparent; color: var(--text-secondary);
  font-size: 0.7rem; font-weight: 600; font-family: var(--font-mono);
  cursor: pointer; transition: all var(--transition-fast);
}
.toggle-btn.active { background: rgba(168,85,247,0.2); border-color: var(--accent-primary); color: var(--accent-primary); }
.toggle-btn:hover { border-color: var(--accent-primary); }

.section-label { font-size: 0.75rem; font-weight: 600; color: var(--text-secondary); display: block; margin-bottom: 8px; }
.effect-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
.effect-btn {
  display: flex; flex-direction: column; align-items: center; gap: 2px;
  padding: 8px 4px; border: 1px solid var(--border-glass); border-radius: var(--radius-sm);
  background: transparent; color: var(--text-secondary);
  cursor: pointer; transition: all var(--transition-fast);
}
.effect-btn:hover { border-color: var(--accent-primary); background: rgba(168,85,247,0.08); }
.effect-btn.active {
  border-color: var(--accent-primary); background: rgba(168,85,247,0.2);
  color: var(--text-primary); box-shadow: 0 0 12px var(--accent-glow);
}
.effect-emoji { font-size: 1.2rem; }
.effect-name { font-size: 0.65rem; font-weight: 600; font-family: var(--font-mono); }

.divider { height: 1px; background: var(--border-glass); }

.screenshot-btn {
  width: 100%; padding: 10px; border: none; border-radius: var(--radius-sm);
  background: var(--accent-gradient); color: white;
  font-weight: 600; font-size: 0.85rem; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 6px;
  transition: all var(--transition-fast);
}
.screenshot-btn:hover { transform: scale(1.02); box-shadow: 0 4px 20px var(--accent-glow); }
.screenshot-btn:active { transform: scale(0.98); }

.shortcuts { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.shortcut-label { font-size: 0.65rem; color: var(--text-muted); }
kbd {
  font-size: 0.6rem; font-family: var(--font-mono); padding: 2px 6px;
  border: 1px solid var(--border-glass); border-radius: 3px;
  background: rgba(255,255,255,0.05); color: var(--text-secondary);
}

.collapse-enter-active, .collapse-leave-active { transition: all 0.3s ease; overflow: hidden; }
.collapse-enter-from, .collapse-leave-to { opacity: 0; max-height: 0; }
.collapse-enter-to, .collapse-leave-from { max-height: 500px; }

@media (max-width: 640px) {
  .control-panel { width: auto; left: 12px; right: 12px; bottom: 8px; }
  .effect-grid { grid-template-columns: repeat(5, 1fr); }
}
</style>
