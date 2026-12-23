<script setup>
import { computed } from 'vue'

const props = defineProps({
  inventory: {
    type: Object,
    required: true,
  },
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '재고 관리 분석',
    subtitle: '제품별 재고 수준과 월별 수요 균형',
    itemCount: '관리 품목',
    onHand: '현재 재고',
    nextDemand: '다음 달 예상 수요',
    atRisk: '점검 필요 품목',
    averageCoverage: '평균 재고 커버리지',
    days: '일',
    unit: '사업부',
    chartTitle: '월말 재고 - 월 수요',
    surplus: '재고 여유',
    shortage: '수요 초과',
    item: '제품',
    group: '사업부',
    stock: '현재 재고',
    demand: '월 예상 수요',
    safety: '안전재고',
    coverage: '커버리지',
    status: '상태',
    healthy: '양호',
    warning: '주의',
    shortageStatus: '부족',
    unknown: '기준 없음',
    safetyNote: '상태는 CSV의 안전재고 기준을 사용합니다.',
    demandNote: '안전재고가 없는 품목은 월 수요 대비 재고 수준으로 상태를 추정합니다.',
    emptyTitle: '재고 분석에 필요한 데이터가 없습니다',
    emptyDescription: '제품명과 현재 재고 열이 있는 CSV를 업로드해 주세요. 수요·안전재고 열이 있으면 부족 위험과 커버리지도 분석할 수 있습니다.',
    noGroups: '월별 재고·수요 데이터가 없어 사업부 차트를 만들 수 없습니다.',
  },
  en: {
    title: 'Inventory management analysis',
    subtitle: 'Stock levels and monthly demand balance by product',
    itemCount: 'Managed items',
    onHand: 'On-hand inventory',
    nextDemand: 'Next-month expected demand',
    atRisk: 'Items to review',
    averageCoverage: 'Average inventory coverage',
    days: 'days',
    unit: 'Business unit',
    chartTitle: 'Month-end stock - monthly demand',
    surplus: 'Surplus',
    shortage: 'Demand exceeds stock',
    item: 'Product',
    group: 'Business unit',
    stock: 'On hand',
    demand: 'Monthly demand',
    safety: 'Safety stock',
    coverage: 'Coverage',
    status: 'Status',
    healthy: 'Healthy',
    warning: 'Watch',
    shortageStatus: 'Low',
    unknown: 'No threshold',
    safetyNote: 'Statuses use safety-stock thresholds supplied in the CSV.',
    demandNote: 'Items without a safety-stock value are assessed against monthly demand.',
    emptyTitle: 'Inventory analysis data is unavailable',
    emptyDescription: 'Upload a CSV with product and on-hand inventory columns. Demand and safety-stock columns enable risk and coverage analysis.',
    noGroups: 'Monthly stock and demand history is unavailable for business-unit charts.',
  },
}

const copy = computed(() => copyByLanguage[props.language] || copyByLanguage.ko)
const groupCharts = computed(() => props.inventory.groups.map((group) => {
  const maximum = Math.max(1, ...group.points.map((point) => Math.abs(point.balance)))
  const chartWidth = 272
  const plotLeft = 12
  const plotWidth = chartWidth - plotLeft - 8
  const baseline = 54
  const halfHeight = 38
  const slot = plotWidth / Math.max(1, group.points.length)
  return {
    ...group,
    baseline,
    bars: group.points.map((point, index) => {
      const height = Math.max(1, (Math.abs(point.balance) / maximum) * halfHeight)
      return {
        ...point,
        x: plotLeft + (index * slot) + (slot * 0.2),
        y: point.balance >= 0 ? baseline - height : baseline,
        width: Math.max(3, slot * 0.6),
        height,
        color: point.balance >= 0 ? '#3b82f6' : '#ef6461',
        label: point.month === '현재' ? point.month : point.month.slice(-2),
      }
    }),
  }
}))

function formatNumber(value) {
  return new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 0,
  }).format(Number(value) || 0)
}

function formatCoverage(value) {
  return value === null || value === undefined
    ? '—'
    : `${formatNumber(value)} ${copy.value.days}`
}

function statusLabel(status) {
  if (status === 'low') return copy.value.shortageStatus
  if (status === 'watch') return copy.value.warning
  if (status === 'healthy') return copy.value.healthy
  return copy.value.unknown
}
</script>

<template>
  <section class="inventory-dashboard" :aria-label="copy.title">
    <header class="inventory-dashboard-heading">
      <div>
        <p>{{ copy.subtitle }}</p>
        <h2>{{ copy.title }}</h2>
      </div>
      <span>{{ formatNumber(inventory.items.length) }} {{ copy.itemCount }}</span>
    </header>

    <template v-if="inventory.items.length">
      <p class="inventory-dashboard-note">
        {{ inventory.hasSafetyStock ? copy.safetyNote : copy.demandNote }}
      </p>

      <div class="inventory-dashboard-metrics">
        <article>
          <span>{{ copy.onHand }}</span>
          <strong>{{ formatNumber(inventory.metrics.totalStock) }}</strong>
        </article>
        <article>
          <span>{{ copy.nextDemand }}</span>
          <strong>{{ formatNumber(inventory.metrics.nextMonthDemand) }}</strong>
        </article>
        <article>
          <span>{{ copy.atRisk }}</span>
          <strong>{{ formatNumber(inventory.metrics.atRiskCount) }}</strong>
        </article>
        <article>
          <span>{{ copy.averageCoverage }}</span>
          <strong>{{ formatCoverage(inventory.metrics.averageCoverageDays) }}</strong>
        </article>
      </div>

      <section v-if="groupCharts.length" class="inventory-dashboard-section">
        <header class="inventory-dashboard-section-heading">
          <h3>{{ copy.chartTitle }}</h3>
          <div class="inventory-dashboard-legend">
            <span><i class="inventory-surplus-dot"></i>{{ copy.surplus }}</span>
            <span><i class="inventory-shortage-dot"></i>{{ copy.shortage }}</span>
          </div>
        </header>
        <div class="inventory-dashboard-charts">
          <article v-for="group in groupCharts" :key="group.name">
            <h4>{{ copy.unit }} · {{ group.name }}</h4>
            <svg
              viewBox="0 0 300 112"
              role="img"
              :aria-label="`${group.name}: ${copy.chartTitle}`"
            >
              <line x1="10" x2="286" :y1="group.baseline" :y2="group.baseline"></line>
              <g v-for="point in group.bars" :key="point.month">
                <rect
                  :x="point.x"
                  :y="point.y"
                  :width="point.width"
                  :height="point.height"
                  :fill="point.color"
                  rx="1"
                ></rect>
                <text :x="point.x + (point.width / 2)" y="104">{{ point.label }}</text>
              </g>
            </svg>
          </article>
        </div>
      </section>
      <p v-else class="inventory-dashboard-note">{{ copy.noGroups }}</p>

      <section class="inventory-dashboard-section">
        <h3>{{ copy.item }}</h3>
        <div class="inventory-dashboard-table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">{{ copy.item }}</th>
                <th scope="col">{{ copy.group }}</th>
                <th scope="col">{{ copy.stock }}</th>
                <th scope="col">{{ copy.demand }}</th>
                <th scope="col">{{ copy.safety }}</th>
                <th scope="col">{{ copy.coverage }}</th>
                <th scope="col">{{ copy.status }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in inventory.items" :key="item.key">
                <th scope="row">{{ item.name }}</th>
                <td>{{ item.group }}</td>
                <td>{{ formatNumber(item.stock) }}</td>
                <td>{{ item.projectedDemand === null ? '—' : formatNumber(item.projectedDemand) }}</td>
                <td>{{ item.safetyStock === null ? '—' : formatNumber(item.safetyStock) }}</td>
                <td>{{ formatCoverage(item.coverageDays) }}</td>
                <td>
                  <span class="inventory-status" :class="`is-${item.status}`">
                    {{ statusLabel(item.status) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
    <section v-else class="inventory-dashboard-empty">
      <h3>{{ copy.emptyTitle }}</h3>
      <p>{{ inventory.reason || copy.emptyDescription }}</p>
    </section>
  </section>
</template>

<style scoped>
.inventory-dashboard {
  display: grid;
  gap: 14px;
  min-width: 0;
  padding: 18px;
  border: 1px solid #e3e9f1;
  border-radius: 10px;
  background: #fff;
  color: #172033;
  box-shadow: 0 5px 18px rgba(30, 50, 80, 0.045);
}

.inventory-dashboard-heading,
.inventory-dashboard-section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.inventory-dashboard-heading p {
  margin: 0 0 4px;
  color: #2563eb;
  font-size: 11px;
  font-weight: 700;
}

.inventory-dashboard-heading h2 {
  margin: 0;
  color: #172033;
  font-size: 19px;
  letter-spacing: -0.035em;
}

.inventory-dashboard-heading > span {
  color: #748096;
  font-size: 11px;
}

.inventory-dashboard-note,
.inventory-dashboard-empty p {
  margin: 0;
  color: #68758a;
  font-size: 11px;
  line-height: 1.6;
}

.inventory-dashboard-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 8px;
}

.inventory-dashboard-metrics article {
  display: grid;
  gap: 6px;
  min-width: 0;
  padding: 11px;
  border: 1px solid #e9edf3;
  border-radius: 7px;
  background: #fbfcfe;
}

.inventory-dashboard-metrics span {
  color: #748096;
  font-size: 10px;
}

.inventory-dashboard-metrics strong {
  color: #263248;
  font-size: 17px;
  font-variant-numeric: tabular-nums;
}

.inventory-dashboard-section {
  display: grid;
  gap: 9px;
  min-width: 0;
}

.inventory-dashboard-section h3 {
  margin: 0;
  color: #263248;
  font-size: 13px;
}

.inventory-dashboard-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  color: #748096;
  font-size: 10px;
}

.inventory-dashboard-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.inventory-dashboard-legend i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.inventory-surplus-dot {
  background: #3b82f6;
}

.inventory-shortage-dot {
  background: #ef6461;
}

.inventory-dashboard-charts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 9px;
}

.inventory-dashboard-charts article {
  min-width: 0;
  padding: 10px;
  border: 1px solid #e9edf3;
  border-radius: 7px;
  background: #fff;
}

.inventory-dashboard-charts h4 {
  margin: 0;
  color: #455168;
  font-size: 11px;
}

.inventory-dashboard-charts svg {
  display: block;
  width: 100%;
  height: 106px;
  overflow: visible;
}

.inventory-dashboard-charts line {
  stroke: #cbd4e1;
  stroke-width: 1;
}

.inventory-dashboard-charts text {
  fill: #8791a3;
  font-size: 8px;
  text-anchor: middle;
}

.inventory-dashboard-table-scroll {
  overflow: auto;
  border: 1px solid #e6ebf2;
  border-radius: 6px;
}

.inventory-dashboard table {
  width: 100%;
  border-collapse: collapse;
  font-size: 11px;
  white-space: nowrap;
}

.inventory-dashboard th,
.inventory-dashboard td {
  padding: 8px 10px;
  border-bottom: 1px solid #edf0f5;
  color: #455168;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.inventory-dashboard thead th {
  background: #f7f9fc;
  color: #68758a;
  font-weight: 600;
}

.inventory-dashboard tbody th,
.inventory-dashboard thead th:first-child,
.inventory-dashboard thead th:nth-child(2),
.inventory-dashboard tbody td:nth-child(2) {
  text-align: left;
}

.inventory-dashboard tbody th {
  color: #263248;
  font-weight: 600;
}

.inventory-dashboard tbody tr:last-child th,
.inventory-dashboard tbody tr:last-child td {
  border-bottom: 0;
}

.inventory-status {
  display: inline-flex;
  padding: 3px 7px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 700;
}

.inventory-status.is-healthy {
  background: #eaf7ef;
  color: #18794e;
}

.inventory-status.is-watch {
  background: #fff5df;
  color: #976800;
}

.inventory-status.is-low {
  background: #fff0ef;
  color: #b42318;
}

.inventory-status.is-unknown {
  background: #f0f2f5;
  color: #68758a;
}

.inventory-dashboard-empty {
  display: grid;
  gap: 6px;
  padding: 16px;
  border: 1px dashed #d9e1eb;
  border-radius: 6px;
  background: #f8fafc;
}

.inventory-dashboard-empty h3 {
  margin: 0;
  color: #263248;
  font-size: 13px;
}

@media (max-width: 640px) {
  .inventory-dashboard {
    padding: 13px;
  }

  .inventory-dashboard-heading,
  .inventory-dashboard-section-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
