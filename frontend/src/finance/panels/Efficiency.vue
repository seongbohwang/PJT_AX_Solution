<script setup>
// 효율성: 현금전환주기 타임라인. 원재료를 사서 팔고 돈을 받기까지 며칠 걸리고, 그동안 현금이 며칠 묶이는가.
import { computed, ref } from 'vue'
import { fmt, statements as s, years } from '../metrics'
import './panel.css'

const props = defineProps({ language: { type: String, default: 'ko' } })
const copy = {
  ko: { year: '기준 연도', cut: '재고 보유일 단축(일)', dio: '재고 보유 일수', dso: '외상 회수 일수', dpo: '외상 지급 일수', ccc: '현금전환주기', freed: '풀리는 현금',
    rows: { stock: '재고 보유', collect: '외상 회수', pay: '외상 지급', locked: '현금 묶임' }, day: '일', vs: '전년',
    note: '재고 보유 일수 = 재고 ÷ 매출원가 × 365, 외상 회수 일수 = 매출채권 ÷ 매출 × 365, 외상 지급 일수 = 매입채무 ÷ 매출원가 × 365입니다. 현금전환주기(재고 + 회수 − 지급)가 길수록 장사에 돈이 오래 묶입니다.' },
  en: { year: 'Year', cut: 'Cut inventory days by', dio: 'Days inventory', dso: 'Days receivable', dpo: 'Days payable', ccc: 'Cash conversion cycle', freed: 'Cash freed',
    rows: { stock: 'Inventory held', collect: 'Collection', pay: 'Supplier payment', locked: 'Cash locked' }, day: 'd', vs: 'prior',
    note: 'Days inventory = inventory ÷ COGS × 365; days receivable = receivables ÷ revenue × 365; days payable = payables ÷ COGS × 365. The longer the cycle (inventory + receivable − payable), the longer cash stays tied up.' },
}
const c = computed(() => copy[props.language] ?? copy.ko)

const year = ref(years.length - 1)
const cut = ref(10)
const days = (i) => {
  const dio = (s.inventory[i] / s.cogs[i]) * 365
  const dso = (s.receivables[i] / s.revenue[i]) * 365
  const dpo = (s.payables[i] / s.cogs[i]) * 365
  return { dio, dso, dpo, ccc: dio + dso - dpo }
}
const d = computed(() => days(year.value))
const prev = computed(() => (year.value > 0 ? days(year.value - 1) : null))
const span = computed(() => d.value.dio + d.value.dso)
const rows = computed(() => [
  { key: 'stock', from: 0, to: d.value.dio, color: '#f59e0b' },
  { key: 'collect', from: d.value.dio, to: span.value, color: '#4f8fd6' },
  { key: 'pay', from: 0, to: d.value.dpo, color: '#2ba37f' },
  { key: 'locked', from: d.value.dpo, to: span.value, color: '#f87171' },
])
const pos = (v) => `${(v / span.value) * 100}%`
const freed = computed(() => (s.cogs[year.value] / 365) * Math.min(cut.value, d.value.dio))
const delta = (k) => (prev.value ? d.value[k] - prev.value[k] : null)
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.year }}
      <select v-model.number="year"><option v-for="(y, i) in years" :key="y" :value="i">{{ y }}</option></select>
    </label>
    <label>{{ c.cut }}<input v-model.number="cut" type="number" min="0" max="120" step="5"></label>
  </div>
  <dl class="fp-cards">
    <div v-for="k in ['dio', 'dso', 'dpo']" :key="k">
      <dt>{{ c[k] }}</dt>
      <dd>{{ fmt(Math.round(d[k]), c.day) }}<small v-if="delta(k) !== null">{{ c.vs }} {{ delta(k) >= 0 ? '+' : '' }}{{ fmt(Math.round(delta(k))) }}</small></dd>
    </div>
    <div :class="delta('ccc') > 0 ? 'caution' : 'good'">
      <dt>{{ c.ccc }}</dt>
      <dd>{{ fmt(Math.round(d.ccc), c.day) }}<small v-if="delta('ccc') !== null">{{ c.vs }} {{ delta('ccc') >= 0 ? '+' : '' }}{{ fmt(Math.round(delta('ccc'))) }}</small></dd>
    </div>
    <div class="good"><dt>{{ c.freed }} (−{{ cut }}{{ c.day }})</dt><dd>{{ fmt(Math.round(freed), '억') }}</dd></div>
  </dl>
  <div class="fp-bars">
    <div v-for="row in rows" :key="row.key" class="fp-bar">
      <span>{{ c.rows[row.key] }}</span>
      <div class="fp-track"><div class="fp-fill" :style="{ left: pos(row.from), width: pos(row.to - row.from), background: row.color }"></div></div>
      <span>{{ fmt(Math.round(row.from)) }}~{{ fmt(Math.round(row.to)) }}{{ c.day }} · {{ fmt(Math.round(row.to - row.from), c.day) }}</span>
    </div>
  </div>
  <p class="fp-note">{{ c.note }}</p>
</template>
