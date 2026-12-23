<script setup>
// 유동성 스트레스 테스트: 매출이 줄고 외상 회수가 늦어지면 1년 안에 갚을 빚을 감당할 수 있는가.
import { computed, ref } from 'vue'
import { fmt, statements as s } from '../metrics'
import './panel.css'

const props = defineProps({ language: { type: String, default: 'ko' } })
const copy = {
  ko: { drop: '매출 감소율(%)', delay: '외상 회수 지연(일)', ratio: '스트레스 후 유동비율', cash: '스트레스 후 현금', gap: '부족 자금', verdict: '판정',
    levels: { good: '여유', caution: '주의 · 자금 조달 필요', alert: '위험' }, now: '현재', after: '스트레스 후', currentRatio: '유동비율', cashRow: '현금', need: '100% 기준',
    note: (d) => `2025년 말 기준입니다. 매출이 줄면 매출에서 매출원가를 뺀 몫(${d.margin}%)만큼 현금이 덜 들어오고, 회수가 늦어지면 그만큼 현금이 매출채권에 묶인다고 가정했습니다. 유동비율은 1년 안에 현금화할 자산 ÷ 1년 안에 갚을 빚입니다.` },
  en: { drop: 'Revenue drop (%)', delay: 'Collection delay (days)', ratio: 'Stressed current ratio', cash: 'Stressed cash', gap: 'Funding gap', verdict: 'Verdict',
    levels: { good: 'Comfortable', caution: 'Caution · needs funding', alert: 'Risk' }, now: 'Now', after: 'Stressed', currentRatio: 'Current ratio', cashRow: 'Cash', need: '100% line',
    note: (d) => `As of end-2025. A revenue drop loses the gross-margin share (${d.margin}%) as cash, and slower collection ties cash up in receivables. Current ratio = assets convertible within a year ÷ debts due within a year.` },
}
const c = computed(() => copy[props.language] ?? copy.ko)

const drop = ref(10)
const delay = ref(15)
const last = s.revenue.length - 1
const margin = 1 - s.cogs[last] / s.revenue[last] // 매출이 줄 때 사라지는 현금 비율
const r = computed(() => {
  const lost = s.revenue[last] * (drop.value / 100) * margin // 덜 들어오는 현금
  const tied = (s.revenue[last] * (1 - drop.value / 100) / 365) * delay.value // 매출채권에 묶이는 현금
  const cash = s.cash[last] - lost - tied
  const before = (s.current[last] / s.currentLiab[last]) * 100
  const after = ((s.current[last] - lost) / s.currentLiab[last]) * 100
  const level = after < 100 ? 'alert' : cash < 0 ? 'caution' : 'good'
  return { cash, before, after, gap: Math.max(0, -cash), level }
})
const scale = (v, max) => `${Math.max(0, Math.min(100, (v / max) * 100))}%`
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.drop }}<input v-model.number="drop" type="number" min="0" max="80" step="5"></label>
    <label>{{ c.delay }}<input v-model.number="delay" type="number" min="0" max="180" step="10"></label>
  </div>
  <dl class="fp-cards">
    <div><dt>{{ c.ratio }}</dt><dd>{{ fmt(r.after, '%') }}<small>{{ c.now }} {{ fmt(r.before, '%') }}</small></dd></div>
    <div><dt>{{ c.cash }}</dt><dd :class="r.cash < 0 ? 'fp-down' : ''">{{ fmt(Math.round(r.cash), '억') }}</dd></div>
    <div><dt>{{ c.gap }}</dt><dd>{{ fmt(Math.round(r.gap), '억') }}</dd></div>
    <div :class="r.level"><dt>{{ c.verdict }}</dt><dd>{{ c.levels[r.level] }}</dd></div>
  </dl>
  <div class="fp-bars">
    <div class="fp-bar">
      <span>{{ c.currentRatio }} · {{ c.now }}</span>
      <div class="fp-track"><div class="fp-fill" :style="{ left: 0, width: scale(r.before, 250), background: '#4f8fd6' }"></div><div class="fp-mark" :style="{ left: scale(100, 250) }"><span>{{ c.need }}</span></div></div>
      <span>{{ fmt(r.before, '%') }}</span>
    </div>
    <div class="fp-bar">
      <span>{{ c.currentRatio }} · {{ c.after }}</span>
      <div class="fp-track"><div class="fp-fill" :style="{ left: 0, width: scale(r.after, 250), background: r.after < 100 ? '#f87171' : '#2ba37f' }"></div><div class="fp-mark" :style="{ left: scale(100, 250) }"></div></div>
      <span>{{ fmt(r.after, '%') }}</span>
    </div>
    <div class="fp-bar">
      <span>{{ c.cashRow }} · {{ c.now }} → {{ c.after }}</span>
      <div class="fp-track"><div class="fp-fill" :style="{ left: 0, width: scale(Math.max(r.cash, 0), s.cash[last]), background: r.cash < 0 ? '#f87171' : '#f59e0b' }"></div></div>
      <span>{{ fmt(s.cash[last], '억') }} → {{ fmt(Math.round(r.cash), '억') }}</span>
    </div>
  </div>
  <p class="fp-note">{{ c.note({ margin: Math.round(margin * 1000) / 10 }) }}</p>
</template>
