<script setup>
// 최근 1년 종가. 마우스를 올리면 그날의 가격이 나온다.
import { computed, ref } from 'vue'

const props = defineProps({
  dates: { type: Array, required: true },
  values: { type: Array, required: true },
})

const W = 600
const H = 240
const PAD = { top: 16, right: 12, bottom: 26, left: 12 }
const hover = ref(null)

const shape = computed(() => {
  const n = props.values.length
  if (n < 2) return null
  const high = Math.max(...props.values)
  const low = Math.min(...props.values)
  const span = high - low || 1
  const x = (i) => PAD.left + (i / (n - 1)) * (W - PAD.left - PAD.right)
  const y = (v) => PAD.top + ((high - v) / span) * (H - PAD.top - PAD.bottom)
  const points = props.values.map((v, i) => [x(i), y(v)])
  const change = (props.values[n - 1] / props.values[0] - 1) * 100
  return { points, path: points.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`).join(''), high, low, change }
})

const won = (v) => `${Math.round(v).toLocaleString()}원`

function move(event) {
  if (!shape.value) return
  const box = event.currentTarget.getBoundingClientRect()
  const px = ((event.clientX - box.left) / box.width) * W
  const n = props.values.length
  const i = Math.round(((px - PAD.left) / (W - PAD.left - PAD.right)) * (n - 1))
  hover.value = Math.max(0, Math.min(n - 1, i))
}
</script>

<template>
  <div v-if="shape" class="line">
    <p class="summary">
      <strong>{{ won(values[values.length - 1]) }}</strong>
      <span :class="shape.change >= 0 ? 'up' : 'down'">{{ shape.change >= 0 ? '▲' : '▼' }} {{ Math.abs(shape.change).toFixed(1) }}%</span>
      <span class="muted">{{ dates[0] }} ~ {{ dates[dates.length - 1] }}</span>
    </p>
    <svg
      :viewBox="`0 0 ${W} ${H}`"
      role="img"
      :aria-label="`${dates[0]} ${won(values[0])} → ${dates[dates.length - 1]} ${won(values[values.length - 1])}`"
      @pointermove="move"
      @pointerleave="hover = null"
    >
      <path :d="shape.path" class="stroke" />
      <text :x="W - PAD.right" :y="PAD.top - 4" text-anchor="end" class="axis">{{ won(shape.high) }}</text>
      <text :x="W - PAD.right" :y="H - 8" text-anchor="end" class="axis">{{ won(shape.low) }}</text>
      <g v-if="hover !== null">
        <line :x1="shape.points[hover][0]" :x2="shape.points[hover][0]" :y1="PAD.top" :y2="H - PAD.bottom" class="rule" />
        <circle :cx="shape.points[hover][0]" :cy="shape.points[hover][1]" r="5" class="dot" />
      </g>
    </svg>
    <p class="tip" aria-live="polite">{{ hover !== null ? `${dates[hover]} · ${won(values[hover])}` : '\u00a0' }}</p>
  </div>
  <p v-else class="muted">–</p>
</template>

<style scoped>
.line {
  margin-top: 14px;
}

.summary {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px 12px;
  margin: 0 0 8px;
}

.summary strong {
  font-size: 22px;
}

.up {
  color: #f87171;
}

.down {
  color: #60a5fa;
}

.muted {
  color: rgba(255, 255, 255, 0.55);
  font-size: 13px;
}

svg {
  display: block;
  width: 100%;
  height: auto;
  cursor: crosshair;
}

.stroke {
  fill: none;
  stroke: #4ade80;
  stroke-width: 2;
  stroke-linejoin: round;
}

.axis {
  fill: rgba(255, 255, 255, 0.5);
  font-size: 12px;
}

.rule {
  stroke: rgba(255, 255, 255, 0.4);
}

.dot {
  fill: #fff;
  stroke: #10151b;
  stroke-width: 2;
}

.tip {
  margin: 4px 0 0;
  color: rgba(255, 255, 255, 0.75);
  font-size: 13px;
}
</style>
