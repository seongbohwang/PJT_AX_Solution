<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  products: {
    type: Array,
    required: true,
  },
  unavailableReason: {
    type: String,
    required: true,
  },
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '제품별 수요 추이 및 예측',
    subtitle: '실제 월별 이력과 마지막 관측월 이후 4개월 추세',
    product: '제품',
    products: '예측 제품',
    searchPlaceholder: '제품명 검색',
    actual: '실제 수요',
    forecast: '예측 수요',
    forecastRange: '추세 참고 범위',
    method: '추세 기반 참고 예측',
    notice: 'CSV의 월별 수요 이력으로 계산한 단순 선형 추세입니다. 예측 기간은 마지막 관측월 다음 달부터 시작하며, 계절성·가격·프로모션 등 외부 요인은 반영하지 않습니다. LLM은 집계 데이터 해석에 사용됩니다.',
    staleNotice: '마지막 관측월이 최근 실적보다 오래되었습니다. 최신 데이터를 반영해 다시 분석하세요.',
    previous12: '이전 12개월',
    previous6: '이전 6개월',
    previous3: '이전 3개월',
    unavailableTitle: '수요 예측에 필요한 데이터가 없습니다',
    historicalRequired: '최소 6개월의 월별 수요 이력과 수량 열이 필요합니다.',
    valueLabel: '예측 수량',
    monthLabel: '예측 월',
  },
  en: {
    title: 'Product demand trend and forecast',
    subtitle: 'Monthly actuals and four trend periods after the latest observation',
    product: 'Product',
    products: 'Forecast products',
    searchPlaceholder: 'Search products',
    actual: 'Actual demand',
    forecast: 'Forecast demand',
    forecastRange: 'Trend reference range',
    method: 'Trend-based reference forecast',
    notice: 'A simple linear trend calculated from monthly demand in the CSV. The forecast starts after the last observed month and does not account for seasonality, pricing, promotions, or other external factors. The LLM interprets aggregate data.',
    staleNotice: 'The latest observed month is not recent. Re-analyze with up-to-date actuals.',
    previous12: 'Previous 12 months',
    previous6: 'Previous 6 months',
    previous3: 'Previous 3 months',
    unavailableTitle: 'Demand forecast data is unavailable',
    historicalRequired: 'At least six months of monthly demand history and a quantity column are required.',
    valueLabel: 'Forecast quantity',
    monthLabel: 'Forecast month',
  },
}

const copy = computed(() => copyByLanguage[props.language] || copyByLanguage.ko)
const searchTerm = ref('')
const selectedProductName = ref(props.products[0]?.name || '')
const selectedRange = ref(12)
const ranges = computed(() => [
  { months: 12, label: copy.value.previous12 },
  { months: 6, label: copy.value.previous6 },
  { months: 3, label: copy.value.previous3 },
])

const forecastMonths = computed(() => props.products[0]?.forecast || [])
const filteredProducts = computed(() => {
  const query = searchTerm.value.trim().toLocaleLowerCase()
  return query
    ? props.products.filter((product) => product.name.toLocaleLowerCase().includes(query))
    : props.products
})
const selectedProduct = computed(() => (
  props.products.find((product) => product.name === selectedProductName.value)
  || props.products[0]
  || null
))
const isStale = computed(() => {
  const lastMonth = props.products[0]?.history.at(-1)?.monthIndex
  const currentMonth = new Date().getFullYear() * 12 + new Date().getMonth()
  return lastMonth !== undefined && lastMonth < currentMonth - 1
})

const chart = computed(() => {
  if (!selectedProduct.value) return null

  const history = selectedProduct.value.history
  const latestMonth = history[history.length - 1]?.monthIndex
  if (latestMonth === undefined) return null

  const firstMonth = latestMonth - selectedRange.value + 1
  const lastForecastMonth = selectedProduct.value.forecast.at(-1)?.monthIndex
  if (lastForecastMonth === undefined) return null

  const actual = history.filter((point) => point.monthIndex >= firstMonth)
  const forecast = selectedProduct.value.forecast
  const values = [
    ...actual.map((point) => point.value),
    ...forecast.flatMap((point) => [point.value, point.low, point.high]),
  ]
  const minimum = Math.min(...values)
  const maximum = Math.max(...values)
  const span = Math.max(1, maximum - minimum)
  const yMinimum = Math.max(0, minimum - span * 0.12)
  const yMaximum = maximum + span * 0.16
  const x = (monthIndex) => 56 + ((monthIndex - firstMonth) / (lastForecastMonth - firstMonth)) * 710
  const y = (value) => 178 - ((value - yMinimum) / (yMaximum - yMinimum)) * 148
  const points = (items) => items.map((point) => `${x(point.monthIndex)},${y(point.value)}`).join(' ')
  const actualPoints = actual.map((point) => ({ ...point, x: x(point.monthIndex), y: y(point.value) }))
  const forecastPoints = forecast.map((point) => ({ ...point, x: x(point.monthIndex), y: y(point.value) }))
  const lastActual = actualPoints[actualPoints.length - 1]
  const bandPoints = lastActual
    ? [
      { x: lastActual.x, y: lastActual.y },
      ...forecast.map((point) => ({ x: x(point.monthIndex), y: y(point.high) })),
      ...forecast.slice().reverse().map((point) => ({ x: x(point.monthIndex), y: y(point.low) })),
      { x: lastActual.x, y: lastActual.y },
    ]
    : []
  const interval = selectedRange.value === 12 ? 3 : selectedRange.value === 6 ? 2 : 1
  const monthIndices = Array.from(
    { length: lastForecastMonth - firstMonth + 1 },
    (_, index) => firstMonth + index,
  )
  const labels = monthIndices.filter((month, index) => (
    index === 0
    || index === monthIndices.length - 1
    || month === latestMonth
    || month > latestMonth
    || index % interval === 0
  ))
  const tickValues = Array.from({ length: 4 }, (_, index) => (
    yMinimum + ((yMaximum - yMinimum) * index) / 3
  ))

  return {
    actualPoints,
    forecastPoints,
    bandPath: bandPoints.length
      ? `${bandPoints.map((point, index) => `${index ? 'L' : 'M'}${point.x} ${point.y}`).join(' ')} Z`
      : '',
    actualPath: actualPoints.length
      ? `M${actualPoints[0].x} ${actualPoints[0].y} ${actualPoints.slice(1).map((point) => `L${point.x} ${point.y}`).join(' ')}`
      : '',
    forecastPath: lastActual
      ? `${lastActual.x},${lastActual.y} ${points(forecast)}`
      : points(forecast),
    labels: labels.map((month) => ({
      month: `${Math.floor(month / 12)}-${String((month % 12) + 1).padStart(2, '0')}`,
      x: x(month),
    })),
    tickValues: tickValues.map((value) => ({ value, y: y(value) })),
  }
})

function formatNumber(value) {
  return new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 0,
  }).format(Number(value) || 0)
}

function valueForMonth(product, monthIndex) {
  return product.forecast.find((point) => point.monthIndex === monthIndex)?.value ?? null
}
</script>

<template>
  <section class="demand-forecast" :aria-label="copy.title">
    <header class="demand-forecast-heading">
      <div>
        <p>{{ copy.subtitle }}</p>
        <h2>{{ copy.title }}</h2>
      </div>
      <span v-if="products.length">{{ formatNumber(products.length) }} {{ copy.products }}</span>
    </header>

    <template v-if="products.length">
      <p class="demand-forecast-notice">{{ copy.notice }}</p>
      <p v-if="isStale" class="demand-forecast-stale">{{ copy.staleNotice }}</p>

      <section class="demand-forecast-table-section">
        <header class="demand-forecast-table-heading">
          <h3>{{ copy.forecast }}</h3>
          <label>
            <span class="sr-only">{{ copy.searchPlaceholder }}</span>
            <input v-model="searchTerm" type="search" :placeholder="copy.searchPlaceholder">
          </label>
        </header>
        <div class="demand-forecast-table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">{{ copy.product }}</th>
                <th v-for="point in forecastMonths" :key="point.month" scope="col">{{ point.month }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="product in filteredProducts" :key="product.name">
                <th scope="row">
                  <button
                    type="button"
                    :aria-pressed="selectedProduct?.name === product.name"
                    @click="selectedProductName = product.name"
                  >
                    {{ product.name }}
                  </button>
                </th>
                <td v-for="point in forecastMonths" :key="point.month">
                  {{ valueForMonth(product, point.monthIndex) === null
                    ? '—'
                    : formatNumber(valueForMonth(product, point.monthIndex)) }}
                </td>
              </tr>
              <tr v-if="!filteredProducts.length">
                <td :colspan="forecastMonths.length + 1">{{ copy.searchPlaceholder }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section v-if="selectedProduct && chart" class="demand-forecast-chart-section">
        <header class="demand-forecast-chart-heading">
          <div>
            <h3>{{ selectedProduct.name }}</h3>
            <span>{{ copy.method }}</span>
          </div>
          <div class="demand-forecast-range-controls" role="group" :aria-label="copy.actual">
            <button
              v-for="range in ranges"
              :key="range.months"
              type="button"
              :aria-pressed="selectedRange === range.months"
              @click="selectedRange = range.months"
            >
              {{ range.label }}
            </button>
          </div>
        </header>
        <div class="demand-forecast-legend">
          <span><i class="demand-forecast-actual-dot"></i>{{ copy.actual }}</span>
          <span><i class="demand-forecast-line-dot"></i>{{ copy.forecast }}</span>
          <span><i class="demand-forecast-band-dot"></i>{{ copy.forecastRange }}</span>
        </div>
        <svg
          class="demand-forecast-chart"
          viewBox="0 0 800 225"
          role="img"
          :aria-label="`${selectedProduct.name}: ${copy.actual}, ${copy.forecast}`"
        >
          <g class="demand-forecast-grid">
            <g v-for="tick in chart.tickValues" :key="tick.y">
              <line x1="56" x2="766" :y1="tick.y" :y2="tick.y"></line>
              <text x="48" :y="tick.y - 4">{{ formatNumber(tick.value) }}</text>
            </g>
          </g>
          <path class="demand-forecast-band" :d="chart.bandPath"></path>
          <path class="demand-forecast-actual-line" :d="chart.actualPath"></path>
          <polyline class="demand-forecast-projection-line" :points="chart.forecastPath"></polyline>
          <g class="demand-forecast-actual-points">
            <circle
              v-for="point in chart.actualPoints"
              :key="point.month"
              :cx="point.x"
              :cy="point.y"
              r="3"
            ></circle>
          </g>
          <g class="demand-forecast-projection-points">
            <circle
              v-for="point in chart.forecastPoints"
              :key="point.month"
              :cx="point.x"
              :cy="point.y"
              r="3.5"
            ></circle>
          </g>
          <g class="demand-forecast-month-labels">
            <text v-for="label in chart.labels" :key="label.month" :x="label.x" y="207">
              {{ label.month }}
            </text>
          </g>
        </svg>
      </section>
    </template>

    <section v-else class="demand-forecast-empty">
      <h3>{{ copy.unavailableTitle }}</h3>
      <p>{{ unavailableReason || copy.historicalRequired }}</p>
    </section>
  </section>
</template>

<style scoped>
.demand-forecast {
  display: grid;
  gap: 14px;
  min-width: 0;
  padding: 18px;
  border: 1px solid var(--ax-border);
  border-radius: 10px;
  background: var(--ax-panel);
  color: var(--ax-text);
  box-shadow: 0 5px 18px rgba(30, 50, 80, 0.045);
}

.demand-forecast-heading,
.demand-forecast-table-heading,
.demand-forecast-chart-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.demand-forecast-heading p {
  margin: 0 0 4px;
  color: #73aaff;
  font-size: 11px;
  font-weight: 700;
}

.demand-forecast-heading h2 {
  margin: 0;
  color: var(--ax-text);
  font-size: 19px;
  letter-spacing: -0.035em;
}

.demand-forecast-heading > span,
.demand-forecast-chart-heading > div > span {
  color: var(--ax-muted);
  font-size: 11px;
}

.demand-forecast-notice,
.demand-forecast-empty p {
  margin: 0;
  color: var(--ax-muted);
  font-size: 11px;
  line-height: 1.6;
}

.demand-forecast-stale {
  margin: 0;
  padding: 8px 10px;
  border-left: 2px solid #f59e0b;
  background: #302313;
  color: #ffd095;
  font-size: 11px;
  line-height: 1.5;
}

.demand-forecast-table-section,
.demand-forecast-chart-section {
  display: grid;
  gap: 10px;
  min-width: 0;
}

.demand-forecast-table-heading h3,
.demand-forecast-chart-heading h3,
.demand-forecast-empty h3 {
  margin: 0;
  color: var(--ax-text);
  font-size: 13px;
}

.demand-forecast-table-heading input {
  width: min(230px, 42vw);
  min-height: 34px;
  padding: 6px 10px;
  border: 1px solid var(--ax-control);
  border-radius: 5px;
  background: var(--ax-panel);
  color: var(--ax-text);
  font: inherit;
  font-size: 11px;
}

.demand-forecast-table-scroll {
  overflow: auto;
  border: 1px solid var(--ax-border);
  border-radius: 6px;
}

.demand-forecast table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  white-space: nowrap;
}

.demand-forecast th,
.demand-forecast td {
  padding: 8px 10px;
  border-bottom: 1px solid var(--ax-grid);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.demand-forecast thead th {
  background: var(--ax-inset);
  color: var(--ax-muted);
  font-weight: 600;
}

.demand-forecast thead th:first-child,
.demand-forecast tbody th {
  position: sticky;
  left: 0;
  text-align: left;
}

.demand-forecast thead th:first-child {
  z-index: 1;
  background: var(--ax-inset);
}

.demand-forecast tbody th {
  background: var(--ax-panel);
}

.demand-forecast tbody td {
  color: var(--ax-body);
}

.demand-forecast tbody tr:last-child th,
.demand-forecast tbody tr:last-child td {
  border-bottom: 0;
}

.demand-forecast tbody th button {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--ax-body);
  font: inherit;
  cursor: pointer;
}

.demand-forecast tbody th button[aria-pressed="true"] {
  color: var(--ax-accent);
  font-weight: 700;
}

.demand-forecast tbody tr > td[colspan] {
  color: var(--ax-muted);
  text-align: center;
}

.demand-forecast-chart-heading h3 {
  margin-bottom: 3px;
}

.demand-forecast-range-controls {
  display: inline-flex;
  flex-wrap: wrap;
  gap: 4px;
}

.demand-forecast-range-controls button {
  min-height: 30px;
  padding: 5px 8px;
  border: 1px solid var(--ax-border);
  border-radius: 4px;
  background: var(--ax-panel);
  color: var(--ax-muted);
  font: inherit;
  font-size: 10px;
  cursor: pointer;
}

.demand-forecast-range-controls button[aria-pressed="true"] {
  border-color: #507bbd;
  background: var(--ax-highlight);
  color: var(--ax-accent);
  font-weight: 700;
}

.demand-forecast-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  color: var(--ax-muted);
  font-size: 10px;
}

.demand-forecast-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.demand-forecast-legend i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.demand-forecast-actual-dot {
  background: #c6d2e2;
}

.demand-forecast-line-dot {
  background: #73aaff;
}

.demand-forecast-band-dot {
  background: #31507e;
}

.demand-forecast-chart {
  display: block;
  width: 100%;
  min-height: 180px;
  overflow: visible;
}

.demand-forecast-grid line {
  stroke: var(--ax-grid);
  stroke-width: 1;
}

.demand-forecast-grid text {
  fill: var(--ax-muted);
  font-size: 9px;
  text-anchor: end;
}

.demand-forecast-band {
  fill: rgba(37, 99, 235, 0.1);
}

.demand-forecast-actual-line {
  fill: none;
  stroke: #c6d2e2;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 2;
}

.demand-forecast-projection-line {
  fill: none;
  stroke: #73aaff;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 2.5;
}

.demand-forecast-actual-points circle {
  fill: var(--ax-panel);
  stroke: #c6d2e2;
  stroke-width: 2;
}

.demand-forecast-projection-points circle {
  fill: var(--ax-panel);
  stroke: #73aaff;
  stroke-width: 2;
}

.demand-forecast-month-labels {
  fill: var(--ax-muted);
  font-size: 9px;
  text-anchor: middle;
}

.demand-forecast-empty {
  display: grid;
  gap: 6px;
  padding: 16px;
  border: 1px dashed var(--ax-border);
  border-radius: 6px;
  background: var(--ax-inset);
}

@media (max-width: 640px) {
  .demand-forecast {
    padding: 13px;
  }

  .demand-forecast-heading,
  .demand-forecast-chart-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .demand-forecast-chart {
    min-height: 150px;
  }
}
</style>
