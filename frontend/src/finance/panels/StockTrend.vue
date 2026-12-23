<script setup>
// 주가 추세: 이동평균, 최근 추세선과 그 연장 구간(80% 범위), 기간별 수익률 표. 추세를 늘린 것이지 예측을 보장하지 않는다.
import { computed, ref } from 'vue'
import { fmt, virtualPrices } from '../metrics'
import './panel.css'

const props = defineProps({
  language: { type: String, default: 'ko' },
  prices: { type: Object, default: null }, // 검색한 회사의 { dates, close }
})
const copy = {
  ko: { horizon: '추세 연장 기간', days: (n) => `${n}거래일`, now: '현재가', trend: '추세(연율)', range: (n) => `${n}거래일 뒤 추세 범위`, vol: '변동성(연율)',
    dir: { up: '상승', down: '하락', flat: '횡보' }, fit: '추세 설명력', chart: '주가와 추세 연장', zone: '추세 연장 구간',
    legend: { close: '종가', ma20: '20일 평균', ma60: '60일 평균', line: '추세선', band: '80% 범위' },
    returns: '기간별 수익률', period: '기간', ret: '수익률', high: '최고가', low: '최저가', way: '방향',
    periods: { 5: '1주', 20: '1개월', 60: '3개월', 120: '6개월', all: '전체' },
    ma: '이동평균 대비 위치', line: '기준선', value: '값', gap: '현재가와 차이', state: '상태', above: '위', below: '아래',
    order: { up: '정배열(20 > 60 > 120일): 상승 흐름', down: '역배열(20 < 60 < 120일): 하락 흐름', mixed: '혼조: 뚜렷한 흐름 없음' },
    note: '추세선은 최근 120거래일 종가(로그)에 직선을 맞춘 것이고, 범위는 최근 60거래일 하루 변동성으로 계산한 80% 구간입니다. 과거 흐름을 늘린 것일 뿐 앞으로의 주가를 보장하지 않으며 투자 권유가 아닙니다.' },
  en: { horizon: 'Extend trend by', days: (n) => `${n} trading days`, now: 'Last price', trend: 'Trend (annualized)', range: (n) => `Trend range in ${n} days`, vol: 'Volatility (annualized)',
    dir: { up: 'Up', down: 'Down', flat: 'Sideways' }, fit: 'Trend fit (R²)', chart: 'Price and trend extension', zone: 'Trend extension',
    legend: { close: 'Close', ma20: '20-day avg', ma60: '60-day avg', line: 'Trend line', band: '80% range' },
    returns: 'Returns by period', period: 'Period', ret: 'Return', high: 'High', low: 'Low', way: 'Direction',
    periods: { 5: '1 week', 20: '1 month', 60: '3 months', 120: '6 months', all: 'All' },
    ma: 'Position vs moving averages', line: 'Average', value: 'Value', gap: 'Price vs average', state: 'State', above: 'Above', below: 'Below',
    order: { up: 'Bullish order (20 > 60 > 120-day)', down: 'Bearish order (20 < 60 < 120-day)', mixed: 'Mixed: no clear trend' },
    note: 'The trend line fits a straight line to log closes over the last 120 trading days; the range is an 80% band from 60-day daily volatility. It only extends the past, does not guarantee future prices, and is not investment advice.' },
}
const c = computed(() => copy[props.language] ?? copy.ko)
const horizon = ref(20)

const p = computed(() => (props.prices?.close?.length > 130 ? props.prices : virtualPrices))
const avg = (list) => list.reduce((a, b) => a + b, 0) / list.length
const ma = (n) => p.value.close.map((_, i, all) => (i + 1 >= n ? avg(all.slice(i + 1 - n, i + 1)) : null))

const r = computed(() => {
  const close = p.value.close
  const n = close.length
  const L = Math.min(120, n)
  const ys = close.slice(n - L).map(Math.log)
  const xs = ys.map((_, i) => i)
  const mx = avg(xs), my = avg(ys)
  const b = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0) / xs.reduce((s, x) => s + (x - mx) ** 2, 0)
  const a = my - b * mx
  const ssr = ys.reduce((s, y, i) => s + (y - (a + b * i)) ** 2, 0)
  const sst = ys.reduce((s, y) => s + (y - my) ** 2, 0)
  const rets = close.slice(n - 61).map((v, i, all) => (i ? Math.log(v / all[i - 1]) : null)).slice(1)
  const sd = Math.sqrt(avg(rets.map((v) => (v - avg(rets)) ** 2)))
  const at = (h) => Math.exp(a + b * (L - 1 + h)) // h거래일 뒤 추세선 값
  const band = (h) => [at(h) * Math.exp(-1.2816 * sd * Math.sqrt(h)), at(h) * Math.exp(1.2816 * sd * Math.sqrt(h))]
  const yearly = (Math.exp(b * 250) - 1) * 100
  return {
    last: close[n - 1], yearly, dir: Math.abs(yearly) < 5 ? 'flat' : yearly > 0 ? 'up' : 'down', r2: 1 - ssr / sst,
    vol: sd * Math.sqrt(250) * 100, at, band, L, n,
  }
})

// 그래프
const W = 640
const H = 250
const PAD = { top: 24, right: 12, bottom: 26, left: 56 }
const chart = computed(() => {
  const { close, dates } = p.value
  const n = close.length
  const m20 = ma(20), m60 = ma(60)
  const future = Array.from({ length: horizon.value }, (_, k) => k + 1)
  const bands = future.map((h) => r.value.band(h))
  const all = [...close, ...bands.flat()]
  const low = Math.min(...all) * 0.98, high = Math.max(...all) * 1.02
  const total = n + horizon.value
  const x = (i) => PAD.left + (i / (total - 1)) * (W - PAD.left - PAD.right)
  const y = (v) => PAD.top + ((high - v) / (high - low)) * (H - PAD.top - PAD.bottom)
  const path = (list, offset = 0) => list.map((v, i) => (v == null ? '' : `${list[i - 1] == null ? 'M' : 'L'}${x(i + offset).toFixed(1)},${y(v).toFixed(1)}`)).join('')
  const start = n - r.value.L
  const trend = [...Array.from({ length: r.value.L }, (_, i) => r.value.at(i - r.value.L + 1)), ...future.map((h) => r.value.at(h))]
  const area = `M${x(n - 1)},${y(close[n - 1])}` + bands.map((bd, k) => `L${x(n + k)},${y(bd[1])}`).join('')
    + bands.map((bd, k) => `L${x(n + k)},${y(bd[0])}`).reverse().join('') + 'Z'
  const ticks = Array.from({ length: 5 }, (_, i) => low + ((high - low) * i) / 4)
  const months = dates.map((d, i) => [d, i]).filter(([d], i) => i === 0 || d.slice(5, 7) !== dates[i - 1].slice(5, 7)).filter((_, i) => i % 2 === 0)
  return { x, y, ticks, months, n, close: path(close), m20: path(m20), m60: path(m60), trend: path(trend, start), area }
})

const periodRows = computed(() => {
  const close = p.value.close
  const n = close.length
  return [5, 20, 60, 120, 'all'].filter((k) => k === 'all' || k < n).map((k) => {
    const part = close.slice(k === 'all' ? 0 : n - 1 - k)
    const ret = (close[n - 1] / part[0] - 1) * 100
    return { key: k, ret, high: Math.max(...part), low: Math.min(...part) }
  })
})
const maRows = computed(() => [20, 60, 120].map((k) => {
  const v = ma(k).at(-1)
  return { k, v, gap: (r.value.last / v - 1) * 100 }
}))
const order = computed(() => {
  const [a, b, d] = maRows.value.map((row) => row.v)
  return a > b && b > d ? 'up' : a < b && b < d ? 'down' : 'mixed'
})
const won = (v) => fmt(Math.round(v), props.language === 'en' ? '' : '원')
const signed = (v) => `${v > 0 ? '+' : ''}${fmt(Math.round(v * 10) / 10, '%')}`
</script>

<template>
  <div class="fp-inputs">
    <label>{{ c.horizon }}
      <select v-model.number="horizon"><option v-for="n in [20, 60]" :key="n" :value="n">{{ c.days(n) }}</option></select>
    </label>
  </div>
  <dl class="fp-cards">
    <div><dt>{{ c.now }}</dt><dd>{{ won(r.last) }}</dd></div>
    <div :class="r.dir === 'up' ? 'good' : r.dir === 'down' ? 'alert' : 'caution'">
      <dt>{{ c.trend }}</dt><dd>{{ c.dir[r.dir] }} {{ signed(r.yearly) }}</dd>
    </div>
    <div><dt>{{ c.range(horizon) }}</dt><dd>{{ won(r.band(horizon)[0]) }}~<br>{{ won(r.band(horizon)[1]) }}</dd></div>
    <div><dt>{{ c.vol }}</dt><dd>{{ fmt(Math.round(r.vol * 10) / 10, '%') }}<small>{{ c.fit }} {{ fmt(Math.round(r.r2 * 100) / 100) }}</small></dd></div>
  </dl>

  <div class="fp-head"><h5>{{ c.chart }}</h5></div>
  <figure class="stock">
    <svg :viewBox="`0 0 ${W} ${H}`" role="img" :aria-label="`${c.chart}: ${c.now} ${won(r.last)}, ${c.range(horizon)} ${won(r.band(horizon)[0])}~${won(r.band(horizon)[1])}`">
      <rect :x="chart.x(chart.n - 0.5)" :y="PAD.top - 16" :width="W - PAD.right - chart.x(chart.n - 0.5)" :height="H - PAD.top - PAD.bottom + 16" class="zone" />
      <text :x="(chart.x(chart.n) + W - PAD.right) / 2" :y="PAD.top - 4" text-anchor="middle" class="zone-label">{{ c.zone }}</text>
      <g v-for="tick in chart.ticks" :key="tick">
        <line :x1="PAD.left" :x2="W - PAD.right" :y1="chart.y(tick)" :y2="chart.y(tick)" class="grid" />
        <text :x="PAD.left - 8" :y="chart.y(tick) + 4" text-anchor="end" class="axis">{{ fmt(Math.round(tick / 100) * 100) }}</text>
      </g>
      <text v-for="[d, i] in chart.months" :key="d" :x="chart.x(i)" :y="H - 8" text-anchor="middle" class="axis">{{ d.slice(2, 7).replace('-', '.') }}</text>
      <path :d="chart.area" class="band" />
      <path :d="chart.m60" class="line" stroke="#4f8fd6" />
      <path :d="chart.m20" class="line" stroke="#f59e0b" />
      <path :d="chart.close" class="line close" stroke="#e5e7eb" />
      <path :d="chart.trend" class="line" stroke="#4ade80" stroke-dasharray="6 5" />
    </svg>
    <figcaption>
      <span><i style="background: #e5e7eb"></i>{{ c.legend.close }}</span>
      <span><i style="background: #f59e0b"></i>{{ c.legend.ma20 }}</span>
      <span><i style="background: #4f8fd6"></i>{{ c.legend.ma60 }}</span>
      <span><i style="background: #4ade80"></i>{{ c.legend.line }}</span>
      <span><i class="swatch"></i>{{ c.legend.band }}</span>
    </figcaption>
  </figure>

  <div class="tables">
    <table>
      <caption>{{ c.returns }}</caption>
      <thead><tr><th scope="col">{{ c.period }}</th><th scope="col">{{ c.ret }}</th><th scope="col">{{ c.high }}</th><th scope="col">{{ c.low }}</th></tr></thead>
      <tbody>
        <tr v-for="row in periodRows" :key="row.key">
          <th scope="row">{{ c.periods[row.key] }}</th>
          <td :class="row.ret > 0 ? 'fp-up' : row.ret < 0 ? 'fp-down' : ''">{{ signed(row.ret) }}</td>
          <td>{{ won(row.high) }}</td>
          <td>{{ won(row.low) }}</td>
        </tr>
      </tbody>
    </table>
    <table>
      <caption>{{ c.ma }}</caption>
      <thead><tr><th scope="col">{{ c.line }}</th><th scope="col">{{ c.value }}</th><th scope="col">{{ c.gap }}</th><th scope="col">{{ c.state }}</th></tr></thead>
      <tbody>
        <tr v-for="row in maRows" :key="row.k">
          <th scope="row">{{ row.k }}{{ language === 'en' ? 'd' : '일' }}</th>
          <td>{{ won(row.v) }}</td>
          <td :class="row.gap >= 0 ? 'fp-up' : 'fp-down'">{{ signed(row.gap) }}</td>
          <td>{{ row.gap >= 0 ? c.above : c.below }}</td>
        </tr>
      </tbody>
      <tfoot><tr><td colspan="4">{{ c.order[order] }}</td></tr></tfoot>
    </table>
  </div>
  <p class="fp-note">{{ c.note }}</p>
</template>

<style scoped>
.stock { margin: 12px 0 0; }
svg { display: block; width: 100%; height: auto; }
.zone { fill: #141a24; }
.zone-label { fill: #8fb4ff; font-size: 11px; font-weight: 600; }
.grid { stroke: rgba(255, 255, 255, 0.08); }
.axis { fill: rgba(255, 255, 255, 0.6); font-size: 11px; }
.line { fill: none; stroke-width: 1.6; }
.line.close { stroke-width: 2; }
.band { fill: rgba(74, 222, 128, 0.16); }
figcaption { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 6px; color: rgba(255, 255, 255, 0.78); font-size: 12px; }
figcaption i { display: inline-block; width: 14px; height: 3px; margin-right: 6px; vertical-align: middle; border-radius: 2px; }
figcaption .swatch { height: 10px; background: rgba(74, 222, 128, 0.3); }
.tables { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; margin: 16px 0 0; }
table { width: 100%; border-collapse: collapse; font-size: 12px; }
caption { margin-bottom: 8px; color: #fff; font-size: 14px; font-weight: 700; text-align: left; }
th, td { padding: 8px 6px; border-bottom: 1px solid rgba(255, 255, 255, 0.08); text-align: right; }
thead th { color: rgba(255, 255, 255, 0.55); font-weight: 600; }
tbody th { color: #fff; text-align: left; }
td { color: rgba(255, 255, 255, 0.85); font-variant-numeric: tabular-nums; }
thead th:first-child { text-align: left; }
tfoot td { padding-top: 10px; border: 0; color: rgba(255, 255, 255, 0.72); text-align: left; }
</style>
