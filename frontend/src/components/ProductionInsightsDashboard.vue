<script setup>
import { computed } from 'vue'

const props = defineProps({
  tasks: {
    type: Array,
    required: true,
  },
  hourlyActuals: {
    type: Array,
    required: true,
  },
  availableMachines: {
    type: Array,
    required: true,
  },
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '생산 실시간 대시보드',
    live: '입력값 반영 중',
    availableMachines: '사용 가능 설비',
    attainment: '생산 계획 달성률',
    completed: '완료',
    inProgress: '진행 중',
    delayed: '지연',
    planVsActual: '라인별 계획 대비 실적',
    planned: '계획 수량',
    actual: '실적 수량',
    productionSummary: '생산 현황',
    completedOrders: '완료 오더',
    remainingOrders: '잔여 오더',
    hourlyTrend: '시간대별 생산 추이',
    orderStatus: '생산 오더 현황',
    processUtilization: '공정별 가동률',
    utilizationNote: '예상 가동률 = 입력 작업 시간 / 8시간 교대',
    line: '라인',
    noMachine: '설비 없음',
  },
  en: {
    title: 'Live production dashboard',
    live: 'Reflecting current inputs',
    availableMachines: 'Available machines',
    attainment: 'Production plan attainment',
    completed: 'Completed',
    inProgress: 'In progress',
    delayed: 'Delayed',
    planVsActual: 'Plan vs. actual by line',
    planned: 'Planned quantity',
    actual: 'Actual quantity',
    productionSummary: 'Production overview',
    completedOrders: 'Completed orders',
    remainingOrders: 'Remaining orders',
    hourlyTrend: 'Production by time',
    orderStatus: 'Production order status',
    processUtilization: 'Process utilization',
    utilizationNote: 'Estimated utilization = entered task time / 8-hour shift',
    line: 'Line',
    noMachine: 'No machine',
  },
}

const copy = computed(() => copyByLanguage[props.language] || copyByLanguage.ko)
const lineNumbers = [1, 2, 3, 4]
const timeLabels = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00']

const plannedQuantity = computed(() => props.tasks.reduce(
  (sum, task) => sum + (Number(task.quantity) || 0),
  0,
))
const actualQuantity = computed(() => props.tasks.reduce(
  (sum, task) => sum + (Number(task.actualQuantity) || 0),
  0,
))
const attainmentRate = computed(() => (
  plannedQuantity.value ? (actualQuantity.value / plannedQuantity.value) * 100 : 0
))
const completedOrders = computed(() => props.tasks.filter((task) => task.status === 'completed').length)
const inProgressOrders = computed(() => props.tasks.filter((task) => task.status === 'in_progress').length)
const delayedOrders = computed(() => props.tasks.filter((task) => task.status === 'delayed').length)
const remainingOrders = computed(() => props.tasks.length - completedOrders.value)

const statusPercentages = computed(() => {
  const total = props.tasks.length || 1
  return {
    completed: (completedOrders.value / total) * 100,
    inProgress: (inProgressOrders.value / total) * 100,
    delayed: (delayedOrders.value / total) * 100,
  }
})

const lineMetrics = computed(() => lineNumbers.map((line) => {
  const lineTasks = props.tasks.filter((task) => Number(task.line) === line)
  return {
    line,
    planned: lineTasks.reduce((sum, task) => sum + (Number(task.quantity) || 0), 0),
    actual: lineTasks.reduce((sum, task) => sum + (Number(task.actualQuantity) || 0), 0),
  }
}))
const maxLinePlan = computed(() => Math.max(1, ...lineMetrics.value.map((line) => line.planned)))

const processMetrics = computed(() => lineNumbers.map((process) => {
  const processTasks = props.tasks.filter((task) => Number(task.line) === process)
  const machine = props.availableMachines.find((item) => item.id.endsWith(String(process).padStart(2, '0')))
  const minutes = processTasks.reduce((sum, task) => sum + (Number(task.durationMinutes) || 0), 0)
  const capacityMinutes = machine && machine.available ? 480 : 0
  return {
    process,
    minutes,
    available: capacityMinutes > 0,
    utilization: capacityMinutes ? (minutes / capacityMinutes) * 100 : 0,
  }
}))
const averageUtilization = computed(() => {
  const onlineProcesses = processMetrics.value.filter((process) => process.available)
  return onlineProcesses.length
    ? onlineProcesses.reduce((sum, process) => sum + process.utilization, 0) / onlineProcesses.length
    : 0
})

const trendPoints = computed(() => {
  const values = props.hourlyActuals.map((value) => Number(value) || 0)
  const maxValue = Math.max(1, ...values)
  return values.map((value, index) => ({
    x: values.length > 1 ? 40 + (620 * index) / (values.length - 1) : 350,
    y: 160 - (value / maxValue) * 112,
  }))
})
const chartPointString = computed(() => trendPoints.value.map(({ x, y }) => `${x},${y}`).join(' '))
const chartAreaPath = computed(() => {
  if (!trendPoints.value.length) return 'M40 160H660Z'
  const first = trendPoints.value[0]
  const rest = trendPoints.value.slice(1).map(({ x, y }) => `L${x} ${y}`).join(' ')
  const last = trendPoints.value[trendPoints.value.length - 1]
  return `M${first.x} ${first.y} ${rest} L${last.x} 160 L${first.x} 160Z`
})
const hourlyTotal = computed(() => props.hourlyActuals.reduce(
  (sum, value) => sum + (Number(value) || 0),
  0,
))
const attainmentStyle = computed(() => ({
  '--attainment': `${Math.min(100, Math.max(0, attainmentRate.value))}%`,
}))

function formatNumber(value) {
  return new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 0,
  }).format(Number(value) || 0)
}

function formatPercent(value) {
  return `${new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 1,
  }).format(Number(value) || 0)}%`
}

function lineBarWidth(value) {
  return `${Math.min(100, Math.max(0, (value / maxLinePlan.value) * 100))}%`
}

function utilizationWidth(value) {
  return `${Math.min(100, Math.max(0, value))}%`
}
</script>

<template>
  <aside class="live-dashboard">
    <header class="live-dashboard-heading">
      <div>
        <p>{{ copy.live }}</p>
        <h2>{{ copy.title }}</h2>
      </div>
      <span>{{ copy.availableMachines }}: {{ availableMachines.filter((machine) => machine.available).length }}</span>
    </header>

    <div class="live-dashboard-grid">
      <article class="live-metric-card live-attainment-card">
        <div class="live-card-heading">
          <h3>{{ copy.attainment }}</h3>
          <span>{{ tasks.length }}</span>
        </div>
        <div class="live-attainment-content">
          <div
            class="live-attainment-ring"
            :style="attainmentStyle"
            role="img"
            :aria-label="`${copy.attainment} ${formatPercent(attainmentRate)}`"
          >
            <span>{{ formatPercent(attainmentRate) }}</span>
          </div>
          <ul class="live-status-legend">
            <li><i class="live-completed-dot"></i><span>{{ copy.completed }}</span><strong>{{ formatPercent(statusPercentages.completed) }}</strong></li>
            <li><i class="live-progress-dot"></i><span>{{ copy.inProgress }}</span><strong>{{ formatPercent(statusPercentages.inProgress) }}</strong></li>
            <li><i class="live-delayed-dot"></i><span>{{ copy.delayed }}</span><strong>{{ formatPercent(statusPercentages.delayed) }}</strong></li>
          </ul>
        </div>
      </article>

      <article class="live-metric-card">
        <div class="live-card-heading">
          <h3>{{ copy.productionSummary }}</h3>
        </div>
        <div class="live-summary-grid">
          <div><span>{{ copy.planned }}</span><strong>{{ formatNumber(plannedQuantity) }}</strong></div>
          <div><span>{{ copy.actual }}</span><strong>{{ formatNumber(actualQuantity) }}</strong></div>
          <div><span>{{ copy.completedOrders }}</span><strong>{{ formatNumber(completedOrders) }}</strong></div>
          <div><span>{{ copy.remainingOrders }}</span><strong>{{ formatNumber(remainingOrders) }}</strong></div>
        </div>
      </article>

      <article class="live-metric-card live-lines-card">
        <div class="live-card-heading">
          <h3>{{ copy.planVsActual }}</h3>
        </div>
        <div class="live-line-legend">
          <span><i class="live-planned-dot"></i>{{ copy.planned }}</span>
          <span><i class="live-actual-dot"></i>{{ copy.actual }}</span>
        </div>
        <div v-for="line in lineMetrics" :key="line.line" class="live-line-row">
          <div class="live-line-label">
            <strong>{{ copy.line }} {{ line.line }}</strong>
            <span>{{ formatNumber(line.actual) }} / {{ formatNumber(line.planned) }}</span>
          </div>
          <div class="live-line-bar">
            <i :style="{ width: lineBarWidth(line.planned) }"></i>
            <b :style="{ width: lineBarWidth(line.actual) }"></b>
          </div>
          <strong class="live-line-rate">{{ formatPercent(line.planned ? (line.actual / line.planned) * 100 : 0) }}</strong>
        </div>
      </article>

      <article class="live-metric-card">
        <div class="live-card-heading">
          <h3>{{ copy.orderStatus }}</h3>
          <strong>{{ formatNumber(tasks.length) }}</strong>
        </div>
        <div class="live-order-stats">
          <div><span>{{ copy.completed }}</span><strong>{{ formatNumber(completedOrders) }}</strong></div>
          <div><span>{{ copy.inProgress }}</span><strong>{{ formatNumber(inProgressOrders) }}</strong></div>
          <div><span>{{ copy.delayed }}</span><strong>{{ formatNumber(delayedOrders) }}</strong></div>
        </div>
        <div class="live-order-bar" aria-hidden="true">
          <i :style="{ width: `${statusPercentages.completed}%` }"></i>
          <b :style="{ width: `${statusPercentages.inProgress}%` }"></b>
          <em :style="{ width: `${statusPercentages.delayed}%` }"></em>
        </div>
      </article>

      <article class="live-metric-card live-trend-card">
        <div class="live-card-heading">
          <h3>{{ copy.hourlyTrend }}</h3>
          <strong>{{ formatNumber(hourlyTotal) }}</strong>
        </div>
        <svg class="live-trend-chart" viewBox="0 0 680 220" role="img" :aria-label="copy.hourlyTrend">
          <g class="live-chart-grid">
            <path d="M40 28H660M40 72H660M40 116H660M40 160H660"></path>
          </g>
          <path class="live-chart-area" :d="chartAreaPath"></path>
          <polyline class="live-chart-line" :points="chartPointString"></polyline>
          <g class="live-chart-points">
            <circle v-for="(point, index) in trendPoints" :key="index" :cx="point.x" :cy="point.y" r="4"></circle>
          </g>
          <g class="live-chart-labels">
            <text v-for="(label, index) in timeLabels" :key="label" :x="trendPoints[index]?.x" y="195">{{ label }}</text>
          </g>
        </svg>
      </article>

      <article class="live-metric-card">
        <div class="live-card-heading">
          <h3>{{ copy.processUtilization }}</h3>
          <strong>{{ formatPercent(averageUtilization) }}</strong>
        </div>
        <div class="live-process-grid">
          <div v-for="item in processMetrics" :key="item.process" class="live-process-item">
            <span>P{{ item.process }} <small v-if="!item.available">{{ copy.noMachine }}</small></span>
            <strong>{{ item.available ? formatPercent(item.utilization) : '—' }}</strong>
            <i><b :style="{ width: utilizationWidth(item.utilization) }"></b></i>
          </div>
        </div>
        <p class="live-dashboard-note">{{ copy.utilizationNote }}</p>
      </article>
    </div>
  </aside>
</template>

<style scoped>
.live-dashboard {
  min-width: 0;
  padding: 18px;
  border: 1px solid #dfe7f1;
  border-radius: 12px;
  background: #fff;
}

.live-dashboard-heading,
.live-card-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.live-dashboard-heading {
  margin-bottom: 14px;
}

.live-dashboard-heading p {
  margin: 0 0 4px;
  color: #2563eb;
  font-size: 11px;
  font-weight: 700;
}

.live-dashboard-heading h2 {
  margin: 0;
  color: #172033;
  font-size: 19px;
  letter-spacing: -0.035em;
}

.live-dashboard-heading > span {
  color: #647086;
  font-size: 11px;
  text-align: right;
}

.live-dashboard-grid {
  display: grid;
  gap: 12px;
}

.live-metric-card {
  min-width: 0;
  padding: 15px;
  border: 1px solid #e5eaf2;
  border-radius: 9px;
  background: #fff;
  box-shadow: 0 4px 14px rgba(30, 50, 80, 0.035);
}

.live-card-heading {
  margin-bottom: 14px;
}

.live-card-heading h3 {
  margin: 0;
  color: #263248;
  font-size: 13px;
}

.live-card-heading > span,
.live-card-heading > strong {
  color: #5b667b;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}

.live-attainment-content {
  display: flex;
  align-items: center;
  gap: 18px;
  min-height: 126px;
}

.live-attainment-ring {
  position: relative;
  display: grid;
  flex: none;
  width: 112px;
  aspect-ratio: 1;
  place-items: center;
  border-radius: 50%;
  background: conic-gradient(#2563eb 0 var(--attainment), #e8edf5 var(--attainment) 100%);
}

.live-attainment-ring::before {
  position: absolute;
  inset: 12px;
  border-radius: 50%;
  background: #fff;
  content: "";
}

.live-attainment-ring span {
  position: relative;
  z-index: 1;
  color: #172033;
  font-size: 19px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}

.live-status-legend {
  display: grid;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.live-status-legend li {
  display: grid;
  grid-template-columns: 8px auto auto;
  align-items: center;
  gap: 7px;
  color: #69758a;
  font-size: 10px;
  white-space: nowrap;
}

.live-status-legend strong {
  color: #263248;
  font-variant-numeric: tabular-nums;
}

.live-status-legend i,
.live-line-legend i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.live-completed-dot,
.live-planned-dot {
  background: #2563eb;
}

.live-progress-dot,
.live-actual-dot {
  background: #14b8a6;
}

.live-delayed-dot {
  background: #f59e0b;
}

.live-summary-grid,
.live-order-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.live-summary-grid > div,
.live-order-stats > div {
  display: grid;
  gap: 5px;
  min-width: 0;
  padding: 10px;
  border: 1px solid #edf0f5;
  border-radius: 7px;
}

.live-summary-grid span,
.live-order-stats span {
  color: #8791a3;
  font-size: 10px;
}

.live-summary-grid strong,
.live-order-stats strong {
  overflow: hidden;
  color: #263248;
  font-size: 16px;
  font-variant-numeric: tabular-nums;
  text-overflow: ellipsis;
}

.live-line-legend {
  display: flex;
  gap: 12px;
  margin: -4px 0 12px;
  color: #758096;
  font-size: 10px;
}

.live-line-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.live-line-row {
  display: grid;
  grid-template-columns: minmax(74px, 1fr) minmax(65px, 1.3fr) auto;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
}

.live-line-label {
  display: grid;
  gap: 2px;
  color: #455168;
  font-size: 10px;
}

.live-line-label span {
  color: #8791a3;
  font-variant-numeric: tabular-nums;
}

.live-line-bar {
  position: relative;
  height: 8px;
  border-radius: 999px;
  background: #edf1f7;
}

.live-line-bar i,
.live-line-bar b {
  position: absolute;
  inset: 0 auto 0 0;
  display: block;
  border-radius: inherit;
}

.live-line-bar i {
  background: #bfdbfe;
}

.live-line-bar b {
  background: #14b8a6;
}

.live-line-rate {
  min-width: 40px;
  color: #263248;
  font-size: 10px;
  font-variant-numeric: tabular-nums;
  text-align: right;
}

.live-order-stats {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.live-order-bar {
  display: flex;
  height: 8px;
  overflow: hidden;
  margin-top: 12px;
  border-radius: 999px;
  background: #edf1f7;
}

.live-order-bar i,
.live-order-bar b,
.live-order-bar em {
  display: block;
  height: 100%;
}

.live-order-bar i {
  background: #2563eb;
}

.live-order-bar b {
  background: #14b8a6;
}

.live-order-bar em {
  background: #f59e0b;
}

.live-trend-chart {
  display: block;
  width: 100%;
  height: 140px;
  overflow: visible;
}

.live-chart-grid path {
  fill: none;
  stroke: #edf0f5;
  stroke-width: 1;
}

.live-chart-area {
  fill: rgba(37, 99, 235, 0.1);
}

.live-chart-line {
  fill: none;
  stroke: #2563eb;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-width: 3;
}

.live-chart-points circle {
  fill: #fff;
  stroke: #2563eb;
  stroke-width: 2.5;
}

.live-chart-labels {
  fill: #909bad;
  font-size: 10px;
  text-anchor: middle;
}

.live-process-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.live-process-item {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 5px 8px;
  padding: 9px;
  border: 1px solid #edf0f5;
  border-radius: 6px;
}

.live-process-item > span {
  color: #758096;
  font-size: 10px;
}

.live-process-item small {
  color: #b42318;
}

.live-process-item > strong {
  color: #263248;
  font-size: 10px;
  font-variant-numeric: tabular-nums;
}

.live-process-item > i {
  grid-column: 1 / -1;
  height: 5px;
  overflow: hidden;
  border-radius: 999px;
  background: #edf1f7;
}

.live-process-item > i > b {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #3b82f6;
}

.live-dashboard-note {
  margin: 10px 0 0;
  color: #8791a3;
  font-size: 10px;
  line-height: 1.5;
}

@media (max-width: 760px) {
  .live-dashboard {
    padding: 14px;
  }
}
</style>
