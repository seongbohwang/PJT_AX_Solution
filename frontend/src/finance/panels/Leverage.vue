<script setup>
// 레버리지: 금리가 오르고 이익이 줄어도 이자를 낼 수 있는가(이자보상배율 = 영업이익 ÷ 이자비용).
import { computed, ref } from 'vue'
import { fmt, statements as s } from '../metrics'
import './panel.css'

const props = defineProps({ language: { type: String, default: 'ko' } })
const copy = {
  ko: { rate: '금리 상승(%p)', profit: '영업이익 변화(%)', nowRate: '현재 평균 금리(추정)', extra: '추가 이자비용', icr: '이자보상배율', room: '버틸 수 있는 금리 상승폭',
    verdict: '판정', levels: { good: '여유 (3배 이상)', caution: '주의 (1~3배)', alert: '위험 (1배 미만)' }, now: '현재', after: '시나리오', debt: '부채비율',
    noRoom: '이미 1배 미만',
    note: '2025년 말 차입금 3,200억 원과 이자비용으로 평균 금리를 추정했습니다. 이자보상배율이 1배 미만이면 영업으로 번 돈으로 이자도 못 낸다는 뜻이고, 3배 이상이면 보통 여유가 있다고 봅니다.' },
  en: { rate: 'Rate rise (%p)', profit: 'Operating profit change (%)', nowRate: 'Avg. rate now (est.)', extra: 'Extra interest', icr: 'Interest coverage', room: 'Rate rise it can absorb',
    verdict: 'Verdict', levels: { good: 'Comfortable (≥3x)', caution: 'Caution (1–3x)', alert: 'Risk (<1x)' }, now: 'Now', after: 'Scenario', debt: 'Debt ratio',
    noRoom: 'Already below 1x',
    note: 'The average rate is estimated from end-2025 borrowings (320 billion won) and interest expense. Coverage below 1x means operating profit cannot cover interest; 3x or more is usually comfortable.' },
}
const c = computed(() => copy[props.language] ?? copy.ko)

const rise = ref(2)
const profit = ref(-10)
const last = s.borrowings.length - 1
const baseRate = s.interest[last] / s.borrowings[last] // 평균 금리
const r = computed(() => {
  const op = s.operating[last] * (1 + profit.value / 100)
  const interest = s.borrowings[last] * (baseRate + rise.value / 100)
  const icr = op / interest
  const room = (op / s.borrowings[last] - baseRate) * 100 // 이자보상배율이 1배가 되는 금리 상승폭
  return { icr, before: s.operating[last] / s.interest[last], extra: interest - s.interest[last], room, level: icr >= 3 ? 'good' : icr >= 1 ? 'caution' : 'alert' }
})
const scale = (v) => `${Math.max(0, Math.min(100, (v / 10) * 100))}%`
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.rate }}<input v-model.number="rise" type="number" min="0" max="15" step="0.5"></label>
    <label>{{ c.profit }}<input v-model.number="profit" type="number" min="-90" max="50" step="5"></label>
  </div>
  <dl class="fp-cards">
    <div><dt>{{ c.nowRate }}</dt><dd>{{ fmt(Math.round(baseRate * 1000) / 10, '%') }}</dd></div>
    <div><dt>{{ c.extra }}</dt><dd>{{ fmt(Math.round(r.extra), '억') }}</dd></div>
    <div><dt>{{ c.room }}</dt><dd>{{ r.room > 0 ? `+${fmt(Math.round(r.room * 10) / 10, '%p')}` : c.noRoom }}</dd></div>
    <div :class="r.level"><dt>{{ c.verdict }}</dt><dd>{{ c.levels[r.level] }}</dd></div>
  </dl>
  <div class="fp-bars">
    <div v-for="row in [[c.now, r.before, '#4f8fd6'], [c.after, r.icr, r.level === 'good' ? '#2ba37f' : r.level === 'caution' ? '#f59e0b' : '#f87171']]" :key="row[0]" class="fp-bar">
      <span>{{ c.icr }} · {{ row[0] }}</span>
      <div class="fp-track">
        <div class="fp-fill" :style="{ left: 0, width: scale(row[1]), background: row[2] }"></div>
        <div class="fp-mark" :style="{ left: scale(1) }"><span v-if="row[0] === c.now">1배</span></div>
        <div class="fp-mark" :style="{ left: scale(3) }"><span v-if="row[0] === c.now">3배</span></div>
      </div>
      <span>{{ fmt(Math.round(row[1] * 10) / 10, '배') }}</span>
    </div>
    <div class="fp-bar">
      <span>{{ c.debt }}</span>
      <div class="fp-track"><div class="fp-fill" :style="{ left: 0, width: `${Math.min(100, (s.liabilities[last] / s.equity[last]) * 100 / 2)}%`, background: '#8b5cf6' }"></div><div class="fp-mark" style="left: 50%"><span>100%</span></div></div>
      <span>{{ fmt(Math.round((s.liabilities[last] / s.equity[last]) * 1000) / 10, '%') }}</span>
    </div>
  </div>
  <p class="fp-note">{{ c.note }}</p>
</template>
