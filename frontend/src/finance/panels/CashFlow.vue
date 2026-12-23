<script setup>
// 현금흐름: 영업으로 번 현금, 설비투자, 잉여현금흐름(FCF) 추이와 2026년 예측(가정을 바꿔 볼 수 있다).
import { computed, ref } from 'vue'
import { fmt, statements as s, years } from '../metrics'
import TrendChart from './TrendChart.vue'
import './panel.css'

const props = defineProps({ language: { type: String, default: 'ko' } })
const copy = {
  ko: { growth: '2026 매출 성장률(%)', capex: '2026 설비투자 계획(억)', ocf: '2026 예상 영업현금흐름', fcf: '2026 예상 잉여현금흐름', total: '4년 누적 잉여현금흐름',
    verdict: '판정', levels: { good: '자체 자금으로 투자 가능', caution: '외부 자금 필요' }, chart: '현금흐름 추이와 2026 예측 (억 원)', zone: '예측 구간',
    ocfLine: '영업현금흐름', capexLine: '설비투자', fcfLine: '잉여현금흐름',
    note: (d) => `2026년 영업현금흐름은 4년 평균 매출 대비 영업현금흐름 비율(${d.ratio}%)에 예상 매출을 곱한 추정치입니다. 잉여현금흐름 = 영업현금흐름 − 설비투자이며, 배당·빚 상환에 쓸 수 있는 돈입니다. 기본 성장률은 최근 3년 평균(${d.cagr}%)입니다.` },
  en: { growth: '2026 revenue growth (%)', capex: '2026 capex plan (100M won)', ocf: '2026 est. operating cash flow', fcf: '2026 est. free cash flow', total: '4-year cumulative FCF',
    verdict: 'Verdict', levels: { good: 'Can self-fund capex', caution: 'Needs external funding' }, chart: 'Cash flow trend and 2026 forecast (100M won)', zone: 'Forecast',
    ocfLine: 'Operating cash flow', capexLine: 'Capex', fcfLine: 'Free cash flow',
    note: (d) => `2026 operating cash flow = 4-year average OCF-to-revenue ratio (${d.ratio}%) × projected revenue. FCF = OCF − capex: cash available for dividends and debt repayment. Default growth is the 3-year average (${d.cagr}%).` },
}
const c = computed(() => copy[props.language] ?? copy.ko)

const n = years.length
const cagr = ((s.revenue[n - 1] / s.revenue[0]) ** (1 / (n - 1)) - 1) * 100 // 최근 3년 연평균 성장률
const ratio = s.cfo.reduce((sum, v, i) => sum + v / s.revenue[i], 0) / n // 평균 영업현금흐름 비율
const growth = ref(Math.round(cagr * 10) / 10)
const capex = ref(900)
const fcfPast = s.cfo.map((v, i) => v - s.capex[i])
const r = computed(() => {
  const ocf = s.revenue[n - 1] * (1 + growth.value / 100) * ratio
  const fcf = ocf - capex.value
  return { ocf, fcf, level: fcf >= 0 ? 'good' : 'caution' }
})
const labels = [...years, '2026E']
const series = computed(() => [
  { label: c.value.ocfLine, values: [...s.cfo, Math.round(r.value.ocf)], color: '#4f8fd6' },
  { label: c.value.capexLine, values: [...s.capex, capex.value], color: '#f59e0b' },
  { label: c.value.fcfLine, values: [...fcfPast, Math.round(r.value.fcf)], color: '#4ade80' },
])
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.growth }}<input v-model.number="growth" type="number" min="-50" max="50" step="0.5"></label>
    <label>{{ c.capex }}<input v-model.number="capex" type="number" min="0" max="3000" step="50"></label>
  </div>
  <dl class="fp-cards">
    <div><dt>{{ c.ocf }}</dt><dd>{{ fmt(Math.round(r.ocf), '억') }}</dd></div>
    <div><dt>{{ c.fcf }}</dt><dd :class="r.fcf < 0 ? 'fp-down' : ''">{{ fmt(Math.round(r.fcf), '억') }}</dd></div>
    <div><dt>{{ c.total }}</dt><dd>{{ fmt(fcfPast.reduce((a, b) => a + b, 0), '억') }}</dd></div>
    <div :class="r.level"><dt>{{ c.verdict }}</dt><dd>{{ c.levels[r.level] }}</dd></div>
  </dl>
  <div class="fp-head"><h5>{{ c.chart }}</h5></div>
  <TrendChart :labels="labels" :series="series" unit="억" :forecast-from="n" :forecast-label="c.zone" />
  <p class="fp-note">{{ c.note({ ratio: Math.round(ratio * 1000) / 10, cagr: Math.round(cagr * 10) / 10 }) }}</p>
</template>
