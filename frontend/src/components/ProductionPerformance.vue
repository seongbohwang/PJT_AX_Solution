<script setup>
import { computed, ref } from 'vue'
import { defectTypes, divisions, months, number, records, signed, sum } from '../productionSamples'

const props = defineProps({
  language: { type: String, required: true },
  quality: Boolean,
})
const copy = computed(() => props.language === 'en' ? {
  planTitle: 'Plan vs. actual', qualityTitle: 'Quality analysis', sample: 'Jan–Aug 2026 · Sample data',
  all: 'All divisions', division: 'Division', plan: 'Planned', production: 'Actual', gap: 'Variance',
  attainment: 'Attainment', monthly: 'Monthly output (units)', inspected: 'Inspected', rejected: 'Rejected',
  rate: 'Defect rate', yield: 'Yield', trend: 'Monthly defect rate', target: 'Target ≤ 2%',
  breakdown: 'Primary defects · Jan–Aug', dimension: 'Dimension', surface: 'Surface', assembly: 'Assembly', function: 'Function',
  note: 'Inspected units include accepted output and rejects. Each reject is counted once by primary defect.',
} : {
  planTitle: '계획 대비 실적', qualityTitle: '품질 분석', sample: '2026년 1~8월 · 가상 생산 데이터',
  all: '전체 사업부', division: '사업부', plan: '계획량', production: '생산 실적', gap: '실적 − 계획',
  attainment: '달성률', monthly: '월별 생산량(개)', inspected: '검사 수량', rejected: '불량 수량',
  rate: '불량률', yield: '양품률', trend: '월별 불량률', target: '목표 2% 이하',
  breakdown: '불량 유형별 수량 및 비중 · 1~8월 누계', dimension: '치수 오차', surface: '외관 불량', assembly: '조립 불량', function: '기능 이상',
  note: '검사 수량은 생산 실적(양품)과 불량 수량의 합입니다. 불량품은 대표 원인 한 가지로 집계합니다.',
})
const group = ref('')
const selected = ref(months.at(-1))
const rows = computed(() => records.filter((row) => !group.value || row.group === group.value))
const percent = (rate) => rate.toFixed(2) + '%'

function summarize(items) {
  const plan = sum(items, 'plan')
  const production = sum(items, 'production')
  const inspected = sum(items, 'inspected')
  const rejected = sum(items, 'rejected')
  return {
    plan, production, gap: production - plan, attainment: production / plan * 100,
    inspected, rejected, rate: rejected / inspected * 100, yield: production / inspected * 100,
  }
}

const total = computed(() => summarize(rows.value))
const metrics = computed(() => props.quality
  ? ['inspected', 'rejected', 'rate', 'yield']
  : ['plan', 'production', 'gap', 'attainment'])
function format(key, value) {
  if (key === 'gap') return signed(value)
  return ['rate', 'yield', 'attainment'].includes(key) ? percent(value) : number(value)
}

const monthly = computed(() => months.map((month) => ({
  month, ...summarize(rows.value.filter((row) => row.month === month)),
})))
const current = computed(() => monthly.value.find((point) => point.month === selected.value))
const maximum = computed(() => {
  const peak = Math.max(...monthly.value.map((p) => props.quality ? p.rate : Math.max(p.plan, p.production)))
  const step = props.quality ? 2 : peak > 400 ? 200 : 40
  return Math.ceil(peak / step) * step
})
const points = computed(() => monthly.value.map((p, i) =>
  `${(i + 0.5) * 100 / months.length},${100 - 100 * p.rate / maximum.value}`,
).join(' '))
const defects = computed(() => defectTypes.map((key, index) => {
  const count = rows.value.reduce((result, row) => result + row.defects[index], 0)
  return { key, count, share: count / total.value.rejected * 100 }
}).sort((a, b) => b.count - a.count))
</script>

<template>
  <section class="report performance" :aria-label="quality ? copy.qualityTitle : copy.planTitle">
    <header>
      <div><h3>{{ quality ? copy.qualityTitle : copy.planTitle }}</h3><p>{{ copy.sample }}</p></div>
      <select v-model="group" :aria-label="copy.division">
        <option value="">{{ copy.all }}</option>
        <option v-for="division in divisions" :key="division.name">{{ division.name }}</option>
      </select>
    </header>
    <div class="numbers">
      <div v-for="key in metrics" :key="key">
        {{ copy[key] }}
        <strong :class="{ negative: (key === 'gap' && total.gap < 0) || (key === 'rate' && total.rate > 2) }">
          {{ format(key, total[key]) }}
        </strong>
      </div>
    </div>
    <div class="caption">
      <h4>{{ quality ? copy.trend : copy.monthly }}</h4>
      <div v-if="quality" class="legend">
        <span><i class="swatch rate"></i>{{ copy.rate }}</span>
        <span><i class="dash"></i>{{ copy.target }}</span>
      </div>
      <div v-else class="legend">
        <span><i class="swatch plan"></i>{{ copy.plan }}</span>
        <span><i class="swatch production"></i>{{ copy.production }}</span>
      </div>
    </div>
    <div class="plot">
      <div v-for="n in [0, 1, 2, 3, 4]" :key="n" class="gridline" :style="{ bottom: n * 25 + '%' }">
        <span>{{ number(maximum * n / 4) }}{{ quality ? '%' : '' }}</span>
      </div>
      <template v-if="quality">
        <div class="target" :style="{ bottom: 200 / maximum + '%' }"></div>
        <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <defs>
            <linearGradient id="defect-fill" x1="0" y1="0" x2="0" y2="1">
              <stop stop-color="#40d8b2" stop-opacity=".18" />
              <stop offset="1" stop-color="#40d8b2" stop-opacity=".015" />
            </linearGradient>
          </defs>
          <polygon :points="`6.25,100 ${points} 93.75,100`" fill="url(#defect-fill)" />
          <polyline :points="points" fill="none" stroke="#46d6b2" stroke-width="2.5" vector-effect="non-scaling-stroke" />
        </svg>
      </template>
      <button v-for="p in monthly" :key="p.month" type="button" :aria-pressed="selected === p.month"
        :aria-label="p.month + ' ' + metrics.map(key => copy[key] + ' ' + format(key, p[key])).join(', ')"
        @pointerenter="selected = p.month" @focus="selected = p.month" @click="selected = p.month">
        <i v-if="quality" class="dot rate" :style="{ bottom: p.rate / maximum * 100 + '%' }"></i>
        <template v-else>
          <i class="bar plan" :style="{ height: p.plan / maximum * 100 + '%' }"></i>
          <i class="bar production" :style="{ height: p.production / maximum * 100 + '%' }"></i>
        </template>
        <span>{{ p.month.slice(-2) }}</span>
      </button>
    </div>
    <div class="readout">
      <b>{{ selected }}</b>
      <span v-for="key in metrics" :key="key">{{ copy[key] }} <b>{{ format(key, current[key]) }}</b></span>
    </div>
    <template v-if="quality">
      <h4>{{ copy.breakdown }}</h4>
      <div class="breakdown">
        <div v-for="defect in defects" :key="defect.key">
          <span>{{ copy[defect.key] }}</span>
          <div><i :style="{ width: defect.share + '%' }"></i></div>
          <b>{{ defect.count }}</b><span>{{ defect.share.toFixed(1) }}%</span>
        </div>
      </div>
      <p class="note">{{ copy.note }}</p>
    </template>
  </section>
</template>

<style scoped src="./productionReport.css"></style>
<style scoped>
.plot { display: flex; position: relative; height: 178px; margin: 7px 0 22px 34px; }
.gridline, .target { position: absolute; width: 100%; border-top: 1px solid var(--ax-grid); }
.gridline span { position: absolute; right: calc(100% + 7px); transform: translateY(-55%); font-size: 10px; }
.target, .dash { border-top: 1.5px dashed #ffab60; }
.dash { width: 18px; }
.plot svg { position: absolute; width: 100%; height: 100%; overflow: visible; }
.plot button {
  flex: 1; display: flex; align-items: flex-end; justify-content: center; position: relative;
  gap: 5%; padding: 0; background: transparent; border: none;
}
.plot button span { position: absolute; top: calc(100% + 7px); font-size: 11px; }
.plot button[aria-pressed=true] { background: #75abff14; color: var(--ax-accent); font-weight: bold; }
.bar { width: 32%; max-width: 22px; border-radius: 3px 3px 0 0; }
.plan { background: #53647d; }
.production { background: #639dff; }
.rate { background: #46d6b2; border-radius: 50%; }
.dot { position: absolute; width: 10px; height: 10px; border: 2px solid var(--ax-panel); transform: translateY(50%); }
[aria-pressed=true] .dot { box-shadow: 0 0 0 3px #46d6b233; }
.readout { display: flex; flex-wrap: wrap; gap: 7px 16px; padding: 10px 12px; background: var(--ax-inset); border-radius: 6px; }
.readout b { color: var(--ax-text); }
.breakdown { display: grid; gap: 9px; }
.breakdown > div { display: grid; align-items: center; gap: 8px; grid-template-columns: 70px 1fr 24px 44px; }
.breakdown > div > div { background: var(--ax-track); border-radius: 5px; }
.breakdown i { display: block; height: 9px; background: #37b9a2; border-radius: 5px; }
.breakdown b, .breakdown span:last-child { text-align: right; }
</style>
