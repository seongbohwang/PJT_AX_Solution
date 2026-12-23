<script setup>
// 여러 계열 꺾은선. forecastFrom 이후는 예측 구간으로 칠하고 점선으로 그린다(생산 AX 수요 예측 차트와 같은 모양).
import { computed } from 'vue'
import { fmt } from '../metrics'

const props = defineProps({
  labels: { type: Array, required: true },
  series: { type: Array, required: true }, // [{ label, values, color }]
  unit: { type: String, default: '' },
  forecastFrom: { type: Number, default: null },
  forecastLabel: { type: String, default: '' },
  active: { type: Number, default: null },
})

const W = 640
const H = 230
const PAD = { top: 26, right: 16, bottom: 28, left: 52 }
const box = computed(() => {
  const all = props.series.flatMap((s) => s.values).filter((v) => v != null)
  // 눈금은 1·2·5 × 10의 거듭제곱 간격으로 깔끔하게
  const raw = (Math.max(...all) - Math.min(0, ...all)) / 4 || 1
  const power = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 5, 10].map((m) => m * power).find((v) => v >= raw)
  const low = Math.floor(Math.min(0, ...all) / step) * step
  const high = Math.ceil(Math.max(...all) / step) * step
  const x = (i) => PAD.left + (i + 0.5) * ((W - PAD.left - PAD.right) / props.labels.length)
  const y = (v) => PAD.top + ((high - v) / (high - low)) * (H - PAD.top - PAD.bottom)
  const ticks = Array.from({ length: Math.round((high - low) / step) + 1 }, (_, i) => low + step * i)
  return { x, y, ticks }
})
const lines = computed(() => props.series.map((s) => {
  const points = s.values.map((v, i) => (v == null ? null : [box.value.x(i), box.value.y(v)]))
  const cut = props.forecastFrom ?? points.length
  const path = (from, to) => points.slice(from, to).filter(Boolean).map((p, i) => `${i ? 'L' : 'M'}${p[0]},${p[1]}`).join('')
  return { ...s, points, solid: path(0, cut), dashed: cut < points.length ? path(cut - 1, points.length) : '' }
}))
</script>

<template>
  <figure class="trend">
    <svg :viewBox="`0 0 ${W} ${H}`" role="img"
      :aria-label="series.map((s) => `${s.label}: ${labels.map((l, i) => `${l} ${s.values[i] == null ? '-' : fmt(s.values[i], unit)}`).join(', ')}`).join('; ')">
      <rect v-if="forecastFrom != null" :x="box.x(forecastFrom) - (box.x(1) - box.x(0)) / 2" :y="PAD.top - 18"
        :width="W - PAD.right - box.x(forecastFrom) + (box.x(1) - box.x(0)) / 2" :height="H - PAD.top - PAD.bottom + 18" class="zone" />
      <text v-if="forecastFrom != null" :x="(box.x(forecastFrom) + W - PAD.right) / 2" :y="PAD.top - 6" text-anchor="middle" class="zone-label">{{ forecastLabel }}</text>
      <g v-for="tick in box.ticks" :key="tick">
        <line :x1="PAD.left" :x2="W - PAD.right" :y1="box.y(tick)" :y2="box.y(tick)" :class="Math.abs(tick) < 1e-9 ? 'zero' : 'grid'" />
        <text :x="PAD.left - 8" :y="box.y(tick) + 4" text-anchor="end" class="axis">{{ fmt(Math.round(tick)) }}</text>
      </g>
      <line v-if="active != null" :x1="box.x(active)" :x2="box.x(active)" :y1="PAD.top" :y2="H - PAD.bottom" class="active" />
      <text v-for="(label, i) in labels" :key="label" :x="box.x(i)" :y="H - 8" text-anchor="middle" :class="['axis', { on: i === active }]">{{ label }}</text>
      <g v-for="line in lines" :key="line.label">
        <path :d="line.solid" :stroke="line.color" class="line" />
        <path v-if="line.dashed" :d="line.dashed" :stroke="line.color" class="line" stroke-dasharray="6 5" />
        <circle v-for="(p, i) in line.points" v-show="p" :key="i" :cx="p?.[0]" :cy="p?.[1]" r="3.5" :fill="line.color" />
      </g>
    </svg>
    <figcaption>
      <span v-for="line in series" :key="line.label"><i :style="{ background: line.color }"></i>{{ line.label }}</span>
    </figcaption>
  </figure>
</template>

<style scoped>
.trend { margin: 16px 0 0; }
svg { display: block; width: 100%; height: auto; }
.zone { fill: #141a24; }
.zone-label { fill: #8fb4ff; font-size: 11px; font-weight: 600; }
.grid { stroke: rgba(255, 255, 255, 0.08); }
.zero { stroke: rgba(255, 255, 255, 0.35); }
.active { stroke: rgba(255, 255, 255, 0.45); stroke-dasharray: 3 4; }
.axis { fill: rgba(255, 255, 255, 0.6); font-size: 11px; }
.axis.on { fill: #8fb4ff; font-weight: 700; }
.line { fill: none; stroke-width: 2.2; }
figcaption { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 6px; color: rgba(255, 255, 255, 0.78); font-size: 12px; }
figcaption i { display: inline-block; width: 14px; height: 3px; margin-right: 6px; vertical-align: middle; border-radius: 2px; }
</style>
