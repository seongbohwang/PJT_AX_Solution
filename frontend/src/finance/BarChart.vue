<script setup>
// 3년 실적: 항목마다 따로 그린 막대(크기가 달라 한 축에 그리지 않는다). 금액은 막대 위 한 줄에, 연도는 아래 한 줄에 둔다.
defineProps({ results: { type: Object, required: true } })

const W = 600
const H = 150
const TOP = 30
const BOTTOM = 26

function bars(row) {
  const values = row.values.map((v) => v ?? 0)
  const high = Math.max(0, ...values)
  const low = Math.min(0, ...values)
  const span = high - low || 1
  const y = (v) => TOP + ((high - v) / span) * (H - TOP - BOTTOM)
  const step = W / values.length
  return values.map((v, i) => ({
    x: i * step + step * 0.3,
    width: step * 0.4,
    y: Math.min(y(v), y(0)),
    height: Math.max(Math.abs(y(v) - y(0)), 1),
    zero: y(0),
    negative: v < 0,
    center: i * step + step / 2,
  }))
}
</script>

<template>
  <div class="charts">
    <figure v-for="row in results.rows" :key="row.label">
      <figcaption>{{ row.label }}</figcaption>
      <svg :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="`${row.label}: ${results.years.map((y, i) => `${y} ${row.text[i]}`).join(', ')}`">
        <g v-for="(b, i) in bars(row)" :key="i">
          <rect :x="b.x" :y="b.y" :width="b.width" :height="b.height" rx="4" :class="{ negative: b.negative }" />
          <text :x="b.center" y="16" text-anchor="middle" :class="['value', { negative: b.negative }]">{{ row.text[i] }}</text>
          <text :x="b.center" :y="H - 6" text-anchor="middle" class="year">{{ results.years[i] }}</text>
        </g>
        <line x1="0" :x2="W" :y1="bars(row)[0].zero" :y2="bars(row)[0].zero" class="zero" />
      </svg>
    </figure>
  </div>
</template>

<style scoped>
.charts {
  display: grid;
  gap: 14px;
  margin-top: 14px;
}

figure {
  margin: 0;
}

figcaption {
  color: rgba(255, 255, 255, 0.62);
  font-size: 13px;
  font-weight: 700;
}

svg {
  display: block;
  width: 100%;
  height: auto;
}

rect {
  fill: #4ade80;
}

rect.negative {
  fill: #60a5fa;
}

.zero {
  stroke: rgba(255, 255, 255, 0.35);
  stroke-width: 1;
}

.value {
  fill: #fff;
  font-size: 15px;
  font-weight: 600;
}

.value.negative {
  fill: #bfdbfe;
}

.year {
  fill: rgba(255, 255, 255, 0.55);
  font-size: 14px;
}
</style>
