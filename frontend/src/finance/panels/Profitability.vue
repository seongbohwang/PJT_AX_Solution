<script setup>
// 수익성: ROE를 순이익률 × 총자산회전율 × 재무레버리지로 나눠, 무엇이 ROE를 움직였는지 본다(듀퐁 분해).
import { computed, ref } from 'vue'
import { fmt, statements as s, years } from '../metrics'
import TrendChart from './TrendChart.vue'
import './panel.css'

const props = defineProps({ language: { type: String, default: 'ko' } })
const copy = {
  ko: { year: '기준 연도', margin: '순이익률', turnover: '총자산회전율', leverage: '재무레버리지', roe: 'ROE', driver: '가장 크게 움직인 요인',
    vs: '전년 대비', none: '비교할 전년 없음', chart: '이익률 추이', op: '영업이익률', net: '순이익률',
    note: 'ROE(자본으로 낸 이익) = 순이익률(매출 중 남긴 이익) × 총자산회전율(자산으로 낸 매출) × 재무레버리지(자본 대비 자산, 빚을 쓴 정도). 레버리지로 오른 ROE는 빚이 늘어난 결과일 수 있어 함께 봐야 합니다.' },
  en: { year: 'Year', margin: 'Net margin', turnover: 'Asset turnover', leverage: 'Financial leverage', roe: 'ROE', driver: 'Biggest driver',
    vs: 'vs prior year', none: 'No prior year', chart: 'Margin trend', op: 'Operating margin', net: 'Net margin',
    note: 'ROE = net margin × asset turnover × financial leverage (assets ÷ equity). ROE lifted by leverage may simply reflect more debt, so read them together.' },
}
const c = computed(() => copy[props.language] ?? copy.ko)

const year = ref(years.length - 1)
const parts = (i) => ({
  margin: (s.net[i] / s.revenue[i]) * 100,
  turnover: s.revenue[i] / s.assets[i],
  leverage: s.assets[i] / s.equity[i],
  roe: (s.net[i] / s.equity[i]) * 100,
})
const now = computed(() => parts(year.value))
const prev = computed(() => (year.value > 0 ? parts(year.value - 1) : null))
// 각 요인이 전년에서 몇 % 바뀌었는지(곱셈 구조라 변화율로 비교)
const driver = computed(() => {
  if (!prev.value) return null
  const keys = ['margin', 'turnover', 'leverage']
  const moves = keys.map((k) => [k, prev.value[k] === 0 ? 0 : (now.value[k] - prev.value[k]) / Math.abs(prev.value[k])])
  return moves.sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0]
})
const change = (k) => (prev.value && Math.round((now.value[k] - prev.value[k]) * 100) !== 0 ? now.value[k] - prev.value[k] : null)
const series = computed(() => [
  { label: c.value.op, values: s.operating.map((v, i) => Math.round((v / s.revenue[i]) * 1000) / 10), color: '#4f8fd6' },
  { label: c.value.net, values: s.net.map((v, i) => Math.round((v / s.revenue[i]) * 1000) / 10), color: '#f59e0b' },
  { label: c.value.roe, values: s.net.map((v, i) => Math.round((v / s.equity[i]) * 1000) / 10), color: '#4ade80' },
])
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.year }}
      <select v-model.number="year"><option v-for="(y, i) in years" :key="y" :value="i">{{ y }}</option></select>
    </label>
  </div>
  <dl class="fp-cards">
    <div v-for="k in ['margin', 'turnover', 'leverage']" :key="k">
      <dt>{{ c[k] }}</dt>
      <dd>
        {{ k === 'margin' ? fmt(now[k], '%') : fmt(Math.round(now[k] * 100) / 100, '배') }}
        <small v-if="change(k) !== null" :class="change(k) >= 0 ? 'fp-up' : 'fp-down'">{{ change(k) >= 0 ? '▲' : '▼' }} {{ fmt(Math.abs(Math.round(change(k) * 100) / 100)) }}</small>
      </dd>
    </div>
    <div :class="now.roe >= 8 ? 'good' : now.roe >= 0 ? 'caution' : 'alert'">
      <dt>= {{ c.roe }}</dt><dd>{{ fmt(now.roe, '%') }}</dd>
    </div>
  </dl>
  <p class="fp-note">
    <strong>{{ c.driver }}:</strong>
    {{ driver ? `${c[driver[0]]} (${c.vs} ${driver[1] >= 0 ? '+' : ''}${fmt(Math.round(driver[1] * 1000) / 10, '%')})` : c.none }}
  </p>
  <div class="fp-head"><h5>{{ c.chart }} (%)</h5></div>
  <TrendChart :labels="years" :series="series" unit="%" :active="year" />
  <p class="fp-note">{{ c.note }}</p>
</template>
