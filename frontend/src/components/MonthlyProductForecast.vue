<script setup>
import { computed, ref } from 'vue'
import { months, number, productForecasts, sum } from '../productionSamples'

const props = defineProps({ language: { type: String, required: true } })
const copy = computed(() => props.language === 'en' ? {
  title: 'Monthly product demand forecast', sample: '2026 · Sample data · Units',
  product: 'Product', all: 'All products', month: 'Month', units: ' units',
  base: 'Baseline', adjusted: 'Order-adjusted forecast', actual: 'Actual demand',
  peak: 'Peak demand', forecast: 'Sep–Dec forecast', error: 'Jan–Aug MAPE',
  future: 'Forecast only',
  note: 'The baseline uses a three-month moving average. The adjusted forecast includes simulated order changes. No actuals are available for Sep–Dec.',
} : {
  title: '월별 제품 수요 예측', sample: '2026년 · 가상 데이터 · 단위(개)',
  product: '제품', all: '전체 제품', month: '기준월', units: '개',
  base: '기본 예측', adjusted: '주문 보정 예측', actual: '실제 수요',
  peak: '최대 수요', forecast: '9~12월 보정 예측 합계', error: '1~8월 평균 절대 백분율 오차',
  future: '예측 구간',
  note: '기본 예측은 직전 3개월 이동평균이며, 보정 예측에는 가상 주문 변동을 반영했습니다. 9~12월은 예측값만 표시합니다.',
})
const product = ref('')
const selectedIndex = ref(months.length)
const step = 54
const monthLabel = (index) => props.language === 'en'
  ? new Date(2026, index, 1).toLocaleString('en-US', { month: 'short' })
  : `${index + 1}월`
const points = computed(() => {
  const products = productForecasts.filter((item) => !product.value || item.name === product.value)
  return products[0].points.map((_, index) => {
    const rows = products.map((item) => item.points[index])
    return {
      index, x: 72 + index * step,
      base: sum(rows, 'base'), adjusted: sum(rows, 'adjusted'),
      actual: index < months.length ? sum(rows, 'actual') : null,
    }
  })
})
const selected = computed(() => points.value[selectedIndex.value])
const history = computed(() => points.value.slice(0, months.length))
const peak = computed(() => history.value.reduce((a, b) => a.actual > b.actual ? a : b))
const forecastTotal = computed(() => sum(points.value.slice(months.length), 'adjusted'))
const ticks = computed(() => {
  const values = points.value.flatMap((p) => [p.base, p.adjusted, p.actual]).filter((v) => v !== null)
  const low = Math.min(...values)
  const high = Math.max(...values)
  const interval = Math.max(5, Math.ceil((high - low) / 25) * 5)
  const start = Math.floor(low / interval) * interval
  const count = Math.ceil((high - start) / interval) + 1
  return Array.from({ length: count }, (_, i) => start + interval * i)
})
function y(value) {
  const start = ticks.value[0]
  return 218 - (value - start) / (ticks.value.at(-1) - start) * 185
}
function error(key) {
  const observed = history.value.filter((p) => p.actual > 0)
  const total = observed.reduce((sum, p) => sum + Math.abs(p[key] - p.actual) / p.actual, 0)
  return (100 * total / observed.length).toFixed(2)
}
const lines = computed(() => ['base', 'adjusted', 'actual'].map((key) => {
  const values = key === 'actual' ? history.value : points.value
  return { key, values, path: values.map((p) => `${p.x},${y(p[key])}`).join(' ') }
}))
</script>

<template>
  <section class="monthly-forecast" :aria-label="copy.title">
    <header>
      <div><h3>{{ copy.title }}</h3><p>{{ copy.sample }}</p></div>
      <select v-model="product" :aria-label="copy.product">
        <option value="">{{ copy.all }}</option>
        <option v-for="item in productForecasts" :key="item.name" :value="item.name">
          {{ item.product[language] }} · {{ item.name }}
        </option>
      </select>
    </header>
    <div class="summary">
      <span>{{ copy.peak }} <strong>{{ monthLabel(peak.index) }} · {{ number(peak.actual) }}{{ copy.units }}</strong></span>
      <span>{{ copy.forecast }} <strong>{{ number(forecastTotal) }}{{ copy.units }}</strong></span>
      <span>{{ copy.error }} <strong>{{ error('base') }}% → {{ error('adjusted') }}%</strong></span>
    </div>
    <div class="plot">
      <svg viewBox="0 0 705 254" role="img" :aria-label="copy.title">
        <rect :x="points[months.length].x - step / 2" y="6" :width="step * 4" height="212" rx="5" fill="#70abff12" />
        <text x="585" y="23" text-anchor="middle" fill="var(--ax-accent)">{{ copy.future }}</text>
        <g v-for="tick in ticks" :key="tick">
          <line x1="45" x2="693" :y1="y(tick)" :y2="y(tick)" stroke="var(--ax-grid)" />
          <text x="39" :y="y(tick) + 4" text-anchor="end">{{ number(tick) }}</text>
        </g>
        <line :x1="selected.x" :x2="selected.x" y1="30" y2="218" stroke="#94a3b8" stroke-dasharray="3 3" />
        <g v-for="line in lines" :key="line.key" :class="line.key">
          <polyline :points="line.path" fill="none" stroke="currentColor" stroke-width="2.2" />
          <g v-for="p in line.values" :key="p.index" :transform="`translate(${p.x} ${y(p[line.key])})`">
            <rect v-if="line.key === 'adjusted'" x="-3" y="-3" width="6" height="6" transform="rotate(45)" />
            <circle v-else-if="line.key === 'actual'" r="3.6" />
          </g>
        </g>
        <g v-for="p in points" :key="p.index">
          <text :x="p.x" y="244" text-anchor="middle" :class="{ active: selectedIndex === p.index }">
            {{ monthLabel(p.index) }}
          </text>
          <rect :x="p.x - step / 2" :width="step" height="254" fill="transparent"
            @pointerenter="selectedIndex = p.index" @click="selectedIndex = p.index" />
        </g>
      </svg>
    </div>
    <div class="legend">
      <select v-model="selectedIndex" :aria-label="copy.month">
        <option v-for="p in points" :key="p.index" :value="p.index">{{ monthLabel(p.index) }}</option>
      </select>
      <span v-for="line in lines" :key="line.key">
        <i :class="line.key"></i>{{ copy[line.key] }}
        <b>{{ selected[line.key] === null ? '—' : number(selected[line.key]) + copy.units }}</b>
      </span>
    </div>
    <p>{{ copy.note }}</p>
  </section>
</template>

<style scoped>
.monthly-forecast { min-width: 0; padding: 17px; border: 1px solid var(--ax-border); border-radius: 12px; background: var(--ax-panel); color: var(--ax-body); font-size: 12px; }
header, .summary, .legend, .legend span { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 16px; }
header, .summary { justify-content: space-between; }
h3, strong, b { color: var(--ax-text); }
h3 { margin: 0; font-size: 18px; }
.summary { margin: 14px 0 4px; padding: 10px 12px; border-radius: 6px; background: var(--ax-inset); }
strong { margin-left: 5px; font-size: 14px; }
.plot { container-type: inline-size; }
svg { display: block; width: 100%; fill: currentColor; font-size: 11px; cursor: crosshair; }
header p { margin-top: 4px; color: var(--ax-muted); }
.active { fill: var(--ax-accent); font-weight: 700; }
@container (max-width: 560px) {
  svg { font-size: 18px; }
  polyline { stroke-width: 3.5; }
}
.base { color: #70abff; stroke-dasharray: 2 4; }
.adjusted { color: #ffa352; stroke-dasharray: 7 5; }
.actual { color: #d8dfe9; }
.legend { margin-top: 10px; }
.legend span { gap: 5px; }
.legend i { width: 20px; border-top: 3px solid; }
.legend .base { border-top-style: dotted; }
.legend .adjusted { border-top-style: dashed; }
select { padding: 5px 8px; border: 1px solid var(--ax-control); border-radius: 5px; color: var(--ax-text); background: var(--ax-panel); font: inherit; }
p { margin: 10px 0 0; line-height: 1.6; }
</style>
