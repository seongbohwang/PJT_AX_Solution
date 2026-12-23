<script setup>
import { ref, watch } from 'vue'

defineProps({
  links: { type: Array, required: true },
  labels: { type: Object, required: true },
})

const root = ref(null)
const toggle = ref(null)
const open = ref(false)
const roomAbove = ref(0)
let closeTimer

function cancelClose() {
  clearTimeout(closeTimer)
}

function onPointerEnter(event) {
  if (event.pointerType === 'mouse') open.value = true
}

function onPointerLeave(event) {
  if (event.pointerType !== 'mouse' || !open.value) return
  // Allow a diagonal pointer path from the breadcrumb to the lower links.
  closeTimer = setTimeout(() => { open.value = false }, 220)
}

function onFocus(event) {
  if (event.target.matches(':focus-visible')) open.value = true
}

function closeOutside(event) {
  if (!root.value.contains(event.target)) open.value = false
}

function onEscape(event) {
  if (event.key !== 'Escape') return
  if (root.value.contains(document.activeElement)) toggle.value.focus()
  open.value = false
}

watch(open, (visible, _, onCleanup) => {
  if (!visible) return
  roomAbove.value = root.value.getBoundingClientRect().top
  document.addEventListener('pointerdown', closeOutside)
  document.addEventListener('focusin', closeOutside)
  document.addEventListener('keydown', onEscape)
  onCleanup(() => {
    cancelClose()
    document.removeEventListener('pointerdown', closeOutside)
    document.removeEventListener('focusin', closeOutside)
    document.removeEventListener('keydown', onEscape)
  })
})
</script>

<template>
  <div ref="root" class="solution-menu" @pointerenter="cancelClose" @pointerleave="onPointerLeave">
    <RouterLink
      :to="{ name: 'solutions' }" class="overview"
      @pointerenter="onPointerEnter" @focus="onFocus"
    >
      {{ labels.menuAi }}
    </RouterLink>
    <button
      ref="toggle" type="button" :aria-label="labels.menuAi"
      aria-controls="solution-options" :aria-expanded="open"
      @click="open = !open"
    >
      <svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5" /></svg>
    </button>
    <div v-show="open" id="solution-options" class="options" :style="{ '--room-above': roomAbove + 'px' }">
      <ul>
        <li v-for="key in links" :key="key">
          <RouterLink :to="{ name: key }" @click="open = false">
            {{ labels[key] }}
            <svg viewBox="0 0 16 16" aria-hidden="true">
              <path v-if="$route.name === key" d="m2 8 4 4 8-8" />
              <path v-else d="m6 3 5 5-5 5" />
            </svg>
          </RouterLink>
        </li>
      </ul>
    </div>
  </div>
</template>

<style scoped>
.solution-menu {
  position: relative;
  display: inline-flex;
  align-items: center;
  margin: -8px -4px;
}
a { color: inherit; text-decoration: none; }
.overview { padding: 8px 4px; }
.overview:focus-visible, .solution-menu:has([aria-expanded="true"]) .overview {
  color: white;
  text-decoration: underline;
  text-underline-offset: 4px;
}
button {
  display: grid;
  place-items: center;
  padding: 0;
  width: 28px;
  height: 32px;
  border: 0;
  background: transparent;
  color: inherit;
}
button:hover, button[aria-expanded="true"] { color: white; }
svg { width: 13px; flex: none; fill: none; stroke: currentColor; stroke-width: 1.6; }
.options {
  position: absolute;
  z-index: 3;
  top: 50%;
  left: 100%;
  transform: translateY(max(-50%, -8px - var(--room-above)));
  width: min(180px, 100vw - 164px);
  padding-left: 4px;
}
ul {
  margin: 0;
  padding: 4px;
  list-style: none;
  border: 1px solid #383838;
  border-radius: 7px;
  background: #000;
  box-shadow: 0 6px 20px #0006;
}
li a {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 4px;
  min-height: 36px;
  padding: 0 10px;
  border-radius: 4px;
  color: #f4f4f4;
  font-size: 13px;
  font-weight: 600;
}
li a[aria-current] { color: #91bfff; }
li a:hover, li a:focus-visible { background: #252525; }

@media (max-width: 520px) {
  .options { transform: translateY(-23px); }
}
@media (max-width: 380px) {
  .solution-menu:lang(en) { font-size: 12px; }
  .solution-menu:lang(en) button { width: 24px; }
  .options:lang(en) { width: min(180px, 100vw - 188px); }
  li a:lang(en) { padding: 0 5px; font-size: 12px; }
}
</style>
