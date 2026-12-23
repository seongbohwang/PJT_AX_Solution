<script setup>
import { computed, ref, watch } from 'vue'
import { divisions, months, number, records, signed, sum } from '../productionSamples'

const props = defineProps({ language: { type: String, required: true } })
const copy = computed(() => props.language === 'en' ? {
  title: 'Inventory analysis', sample: '2026 · Sample production data · Units',
  month: 'Month', group: 'Division', all: 'All divisions', from: 'From', to: 'Through', reset: 'Reset',
  opening: 'Opening stock', production: 'Production', demand: 'Demand', closing: 'Closing stock',
  balance: 'Net change', stock: 'Month-end inventory', flow: 'Production − demand',
  detail: 'Inventory records', rows: 'rows', surplus: 'Production surplus', deficit: 'Demand surplus',
  any: 'All changes', allMonths: 'All months', download: 'Export CSV', empty: 'No records match these filters.',
  hint: 'Select a month on a chart to filter the table. Select it again to clear.',
} : {
  title: '재고 관리 분석', sample: '2026년 · 가상 생산 데이터 · 단위(개)',
  month: '기준월', group: '사업부', all: '전체 사업부', from: '시작월', to: '종료월', reset: '초기화',
  opening: '기초 재고', production: '생산량', demand: '수요량', closing: '기말 재고',
  balance: '재고 증감', stock: '월말 재고', flow: '생산량 − 수요량',
  detail: '월별 재고 내역', rows: '건', surplus: '생산 초과', deficit: '수요 초과',
  any: '전체 증감', allMonths: '전체 월', download: 'CSV 다운로드', empty: '조건에 맞는 재고 내역이 없습니다.',
  hint: '그래프에서 월을 선택하면 아래 표에 해당 월만 표시됩니다. 다시 선택하면 해제됩니다.',
})

const group = ref('')
const start = ref(months[0])
const end = ref(months.at(-1))
const tableMonth = ref('')
const change = ref('')
const sortKey = ref('month')
const direction = ref(1)
const tableWrap = ref(null)
const columns = ['month', 'group', 'opening', 'production', 'demand', 'closing', 'balance']
const period = computed(() => months.filter((m) => m >= start.value && m <= end.value))
const groups = computed(() => divisions.filter((d) => !group.value || d.name === group.value))
const rows = computed(() => records.filter((row) =>
  (!group.value || row.group === group.value) && period.value.includes(row.month),
))
const totals = computed(() => period.value.map((month) => {
  const items = rows.value.filter((row) => row.month === month)
  return { month, items, total: sum(items, 'closing') }
}))
const summary = computed(() => ({
  closing: totals.value.at(-1).total,
  production: sum(rows.value, 'production'),
  demand: sum(rows.value, 'demand'),
  balance: sum(rows.value, 'balance'),
}))
const stockMax = computed(() => {
  const step = group.value ? 100 : 400
  return Math.ceil(Math.max(...totals.value.map((item) => item.total)) / step) * step
})
// All five panels share one zero line and scale for direct comparison.
const balanceMax = Math.max(...records.map((row) => Math.abs(row.balance)))
const charts = computed(() => groups.value.map((division) => {
  const items = rows.value.filter((row) => row.group === division.name)
  return { ...division, items, net: sum(items, 'balance') }
}).sort((a, b) => Number(b.name === 'DP') - Number(a.name === 'DP')))

const visible = computed(() => {
  const items = rows.value.filter((row) =>
    (!tableMonth.value || row.month === tableMonth.value)
    && (!change.value || (change.value === 'up' ? row.balance > 0 : row.balance < 0)),
  )
  const key = sortKey.value
  return items.sort((a, b) => direction.value * (
    typeof a[key] === 'number' ? a[key] - b[key] : a[key].localeCompare(b[key])
  ))
})

watch([start, end], () => {
  if (!period.value.includes(tableMonth.value)) tableMonth.value = ''
})
watch(visible, () => tableWrap.value?.scrollTo({ top: 0 }))

function reset() {
  start.value = months[0]
  end.value = months.at(-1)
  group.value = tableMonth.value = change.value = ''
  sortKey.value = 'month'
  direction.value = 1
}
function toggleMonth(month) {
  tableMonth.value = tableMonth.value === month ? '' : month
}
function sortBy(key) {
  direction.value = key === sortKey.value ? -direction.value : 1
  sortKey.value = key
}
function download() {
  const lines = [
    columns.map((key) => copy.value[key]),
    ...visible.value.map((row) => columns.map((key) => row[key])),
  ]
  const csv = lines.map((line) => line.join(',')).join('\r\n')
  const link = document.createElement('a')
  link.href = URL.createObjectURL(new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }))
  link.download = `inventory-${group.value || 'all'}-${start.value}-${end.value}.csv`
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 1000)
}
</script>

<template>
  <section class="report analysis" :aria-label="copy.title">
    <header>
      <div><h3>{{ copy.title }}</h3><p>{{ copy.sample }}</p></div>
      <div class="tools">
        <select v-model="group" :aria-label="copy.group">
          <option value="">{{ copy.all }}</option>
          <option v-for="d in divisions" :key="d.name">{{ d.name }}</option>
        </select>
        <select v-model="start" :aria-label="copy.from" @change="end = end < start ? start : end">
          <option v-for="m in months" :key="m" :value="m">{{ m }}</option>
        </select>
        <span>–</span>
        <select v-model="end" :aria-label="copy.to" @change="start = start > end ? end : start">
          <option v-for="m in months" :key="m" :value="m">{{ m }}</option>
        </select>
        <button class="action" type="button" @click="reset">{{ copy.reset }}</button>
      </div>
    </header>
    <div class="numbers">
      <div v-for="(value, key) in summary" :key="key">
        {{ copy[key] }}
        <strong :class="{ positive: key === 'balance' && value > 0, negative: key === 'balance' && value < 0 }">
          {{ key === 'balance' ? signed(value) : number(value) }}
        </strong>
      </div>
    </div>
    <div class="analysis-grid">
      <article class="wide stock-chart">
        <div class="caption">
          <h4>{{ copy.stock }}</h4>
          <div class="legend">
            <span v-for="d in groups" :key="d.name"><i class="swatch" :style="{ background: d.color }"></i>{{ d.name }}</span>
          </div>
        </div>
        <div class="graph">
          <div v-for="n in [0, 1, 2, 3, 4]" :key="n" class="tick" :style="{ bottom: 25 * n + '%' }">
            <span>{{ number(stockMax * n / 4) }}</span>
          </div>
          <button v-for="item in totals" :key="item.month" type="button" :aria-pressed="item.month === tableMonth"
            :aria-label="item.month + ' ' + copy.stock + ' ' + item.total" @click="toggleMonth(item.month)">
            <span class="stack" :style="{ height: 100 * item.total / stockMax + '%' }">
              <i v-for="row in item.items" :key="row.group" :style="{ background: row.color, flex: row.closing }"
                :title="item.month + ' · ' + row.group + ' · ' + number(row.closing)"></i>
              <b>{{ number(item.total) }}</b>
            </span>
            <span class="axis">{{ item.month.slice(-2) }}</span>
          </button>
        </div>
      </article>
      <article v-for="(chart, index) in charts" :key="chart.name" :class="{ wide: index === 0 }">
        <div class="caption">
          <h4><i class="swatch" :style="{ background: chart.color }"></i>{{ chart.name }}</h4>
          <span class="net">{{ copy.balance }} <b>{{ signed(chart.net) }}</b></span>
        </div>
        <div class="graph balance">
          <div v-for="n in [-1, 0, 1]" :key="n" class="tick" :class="{ zero: n === 0 }"
            :style="{ bottom: (n + 1) * 50 + '%' }">
            <span>{{ signed(n * balanceMax) }}</span>
          </div>
          <button v-for="row in chart.items" :key="row.month" type="button" :aria-pressed="row.month === tableMonth"
            :aria-label="row.month + ' ' + row.group + ' ' + copy.balance + ' ' + signed(row.balance)"
            @click="toggleMonth(row.month)">
            <i class="bar" :class="{ down: row.balance < 0 }"
              :style="{ height: 50 * Math.abs(row.balance) / balanceMax + '%', background: row.color }">
              <b>{{ signed(row.balance) }}</b>
            </i>
            <span class="axis">{{ row.month.slice(-2) }}</span>
          </button>
        </div>
      </article>
    </div>
    <p class="note">{{ copy.balance }} = {{ copy.flow }} · {{ copy.hint }}</p>
    <div class="caption">
      <h4>{{ copy.detail }} <span class="count">{{ visible.length }} {{ copy.rows }}</span></h4>
      <div class="tools">
        <select v-model="tableMonth" :aria-label="copy.month">
          <option value="">{{ copy.allMonths }}</option>
          <option v-for="month in period" :key="month">{{ month }}</option>
        </select>
        <select v-model="change" :aria-label="copy.balance">
          <option value="">{{ copy.any }}</option>
          <option value="up">{{ copy.surplus }}</option>
          <option value="down">{{ copy.deficit }}</option>
        </select>
        <button type="button" class="action export" :disabled="!visible.length" @click="download">
          <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
            <path d="M8 1v9m-4-4 4 4 4-4M2 10v4h12v-4" fill="none" stroke="currentColor" stroke-width="1.6"/>
          </svg>
          {{ copy.download }}
        </button>
      </div>
    </div>
    <div ref="tableWrap" class="analysis-table-wrap">
      <table :aria-label="copy.detail">
        <thead>
          <tr>
            <th v-for="key in columns" :key="key" scope="col"
              :aria-sort="key !== sortKey ? undefined : direction === 1 ? 'ascending' : 'descending'">
              <button type="button" @click="sortBy(key)">
                {{ copy[key] }} <span aria-hidden="true">{{ key !== sortKey ? '↕' : direction === 1 ? '↑' : '↓' }}</span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visible" :key="row.group + row.month">
            <td>{{ row.month }}</td>
            <th scope="row"><i class="swatch" :style="{ background: row.color }"></i>{{ row.group }}</th>
            <td>{{ number(row.opening) }}</td>
            <td>{{ number(row.production) }}</td>
            <td>{{ number(row.demand) }}</td>
            <td><b>{{ number(row.closing) }}</b></td>
            <td><span :class="row.balance < 0 ? 'negative' : 'positive'">{{ signed(row.balance) }}</span></td>
          </tr>
          <tr v-if="!visible.length"><td class="empty" :colspan="columns.length">{{ copy.empty }}</td></tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<style scoped src="./productionReport.css"></style>
<style scoped>
.analysis-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
article { border: 1px solid var(--ax-border, #dfe7f1); border-radius: 9px; padding: 13px 10px; }
.wide { grid-column: span 2; padding: 14px; }
.caption h4 .swatch, th .swatch { margin-right: 6px; }
.net { color: var(--ax-muted, #61728a); font-size: 11px; }
.net b { margin-left: 3px; color: var(--ax-text, #203653); }
.graph { position: relative; display: flex; height: 112px; margin: 25px 0 22px 22px; }
.wide .graph { height: 160px; margin-left: 28px; }
.stock-chart .graph { margin-left: 34px; }
.tick { position: absolute; width: 100%; border-top: 1px dashed var(--ax-grid, #dce5ef); }
.tick span { position: absolute; right: calc(100% + 5px); transform: translateY(-55%); font-size: 10px; color: var(--ax-muted, #62738b); }
.tick.zero { border-top: 1px solid #92a2b8; }
.graph button {
  position: relative; display: flex; align-items: flex-end; justify-content: center;
  flex: 1; min-width: 0; padding: 0; background: transparent; border: 0;
}
.graph button:hover, .graph button[aria-pressed=true], .graph button:focus-visible { background: var(--ax-highlight, #366bd812); }
.axis { position: absolute; top: calc(100% + 8px); font-size: 10px; }
[aria-pressed=true] .axis { color: var(--ax-accent, #2458bc); font-weight: 800; }
.stack, .bar { width: 68%; max-width: 52px; border-radius: 3px 3px 0 0; }
.stack { position: relative; display: flex; flex-direction: column-reverse; }
.stack i:last-of-type { border-radius: inherit; }
.graph b { position: absolute; bottom: calc(100% + 3px); left: 50%; transform: translateX(-50%); font-size: 10px; color: var(--ax-text, #2a405c); }
.bar { position: absolute; bottom: 50%; font-style: normal; }
.bar.down { top: 50%; bottom: auto; border-radius: 0 0 3px 3px; }
.bar.down b { top: calc(100% + 3px); bottom: auto; }
.analysis-grid > article:not(.wide) .bar b { display: none; }
.analysis-grid > article:not(.wide) button:is(:hover, :focus-visible, [aria-pressed=true]) b {
  display: block; z-index: 1; padding: 1px 3px; border-radius: 3px; background: #213956; color: white;
}
.balance { margin-bottom: 31px; }
.balance .axis { top: calc(100% + 16px); }
.count { margin-left: 5px; color: var(--ax-muted, #55718e); font-size: 11px; }
.report .export { display: inline-flex; align-items: center; gap: 5px; background: #153554; border-color: #153554; color: white; }
.export:disabled { opacity: .45; cursor: default; }
.analysis-table-wrap { max-height: 330px; overflow: auto; border: 1px solid var(--ax-border, #dfe7ef); border-radius: 8px; }
table { border-collapse: separate; border-spacing: 0; white-space: nowrap; width: 100%; }
th, td { text-align: right; padding: 9px; border-bottom: 1px solid var(--ax-grid, #edf1f6); }
tr > :nth-child(-n+2) { text-align: left; }
thead th { position: sticky; top: 0; background: var(--ax-track, #f1f5fa); font-size: 11px; padding: 0; }
thead button { border: none; padding: 11px 8px; background: transparent; }
thead button span { color: var(--ax-muted, #7288a3); }
thead th[aria-sort], thead button:hover { color: var(--ax-accent, #2256a8); }
tbody tr:nth-child(even) { background: var(--ax-inset, #fafcfe); }
tbody tr:hover { background: var(--ax-highlight, #eff6fe); }
td span { display: inline-block; padding: 3px 6px; min-width: 42px; border-radius: 5px; text-align: center; font-weight: 700; }
td .negative { background: var(--ax-bad-bg, #fff0f1); }
td .positive { background: var(--ax-good-bg, #e5f7f1); }
tr td.empty { padding: 22px; text-align: center; }
@container (max-width: 680px) {
  .analysis-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@container (max-width: 380px) {
  .analysis-grid { grid-template-columns: minmax(0, 1fr); }
  .wide { grid-column: auto; padding: 11px 7px; }
  .graph b { font-size: 9px; }
  .tools { gap: 5px; }
  .tools select, .tools button { padding: 5px; font-size: 11px; }
}
@container (max-width: 285px) {
  .graph b { display: none; }
  .graph button:is(:focus-visible, :hover, [aria-pressed=true]) b { display: block; }
}
</style>
