<script setup>
import { computed, reactive, ref } from 'vue'
import InventoryProductionAnalysis from './InventoryProductionAnalysis.vue'

const props = defineProps({
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '현장 물류 운영',
    description: '자재 입고부터 생산 라인 공급, 완제품 이동까지 물류 흐름을 한곳에서 관리합니다.',
    sample: '예시 데이터 · 실제 시스템 미연동',
    overview: '물류 운영 지표',
    openOrders: '미완료 이송 지시',
    queuedOrders: '배차 대기',
    movingOrders: '이송 중',
    lowStockItems: '안전 재고 부족',
    operatingVehicles: '가동 중 운반 설비',
    flowTitle: '생산 물류 흐름',
    flowDescription: '입고, 보관, 생산 공급, 완제품, 출하 단계별 이송 대기 현황입니다.',
    inbound: '입고',
    storage: '원자재 보관',
    lineSupply: '생산 라인 공급',
    finishedGoods: '완제품 보관',
    shipping: '출하',
    waiting: '대기',
    transfersTitle: '이송 지시 및 작업',
    createTransfer: '이송 지시 등록',
    hideForm: '등록 취소',
    searchPlaceholder: '지시 번호, 자재, 위치 검색',
    statusFilter: '상태 필터',
    allStatuses: '전체 상태',
    taskId: '지시 번호',
    material: '자재·제품',
    quantity: '수량',
    origin: '출발 위치',
    destination: '도착 위치',
    priority: '우선순위',
    status: '상태',
    vehicle: '운반 설비',
    statusQueued: '배차 대기',
    statusMoving: '이송 중',
    statusDone: '완료',
    priorityUrgent: '긴급',
    priorityHigh: '높음',
    priorityNormal: '보통',
    unassigned: '미배정',
    noTransfers: '조건에 맞는 이송 지시가 없습니다.',
    newTransferTitle: '이송 지시 입력',
    chooseLocation: '위치를 선택하세요',
    submitTransfer: '지시 추가',
    validationError: '자재명, 출발·도착 위치, 올바른 수량을 입력해 주세요. 출발지와 도착지는 달라야 합니다.',
    inventoryTitle: '재고 및 위치',
    sku: '자재 코드',
    onHand: '현재고',
    safetyStock: '안전 재고',
    location: '보관 위치',
    stockNormal: '정상',
    stockLow: '재고 보충 필요',
    vehiclesTitle: '운반 설비 상태',
    vehicleId: '설비',
    vehicleLocation: '현재 위치',
    battery: '배터리',
    vehicleWorking: '운행 중',
    vehicleCharging: '충전 중',
    vehicleMaintenance: '점검 중',
    integrationTitle: '물류 시스템 구성 및 연계',
    integrationDescription: '계획·실행 시스템과 창고·운반 제어를 연결하는 기본 구성입니다.',
    erpRole: '구매·입고 및 출하 정보',
    mesRole: '생산 오더·라인 자재 요청',
    wmsRole: '재고·로케이션·입출고 관리',
    wcsRole: '이송 작업 배차·경로 제어',
    equipmentRole: 'AGV·지게차·컨베이어 실행',
    locationReceiving: '입고장',
    locationRawWarehouse: '원자재 창고',
    locationLineOne: '조립 1라인',
    locationLineTwo: '조립 2라인',
    locationPackaging: '포장 공정',
    locationFinishedWarehouse: '완제품 창고',
    locationShipping: '출하장',
  },
  en: {
    title: 'Shop-floor Logistics Operations',
    description: 'Manage material receiving, line replenishment, and finished-goods movement in one place.',
    sample: 'Sample data · Not connected to live systems',
    overview: 'Logistics KPIs',
    openOrders: 'Open transfer orders',
    queuedOrders: 'Awaiting dispatch',
    movingOrders: 'In transit',
    lowStockItems: 'Below safety stock',
    operatingVehicles: 'Operating vehicles',
    flowTitle: 'Production material flow',
    flowDescription: 'Open transfer work across receiving, storage, line supply, finished goods, and shipping.',
    inbound: 'Receiving',
    storage: 'Raw material storage',
    lineSupply: 'Line supply',
    finishedGoods: 'Finished goods',
    shipping: 'Shipping',
    waiting: 'waiting',
    transfersTitle: 'Transfer orders and tasks',
    createTransfer: 'Create transfer order',
    hideForm: 'Cancel',
    searchPlaceholder: 'Search order, material, or location',
    statusFilter: 'Filter by status',
    allStatuses: 'All statuses',
    taskId: 'Order ID',
    material: 'Material / product',
    quantity: 'Quantity',
    origin: 'From',
    destination: 'To',
    priority: 'Priority',
    status: 'Status',
    vehicle: 'Vehicle',
    statusQueued: 'Queued',
    statusMoving: 'In transit',
    statusDone: 'Completed',
    priorityUrgent: 'Urgent',
    priorityHigh: 'High',
    priorityNormal: 'Normal',
    unassigned: 'Unassigned',
    noTransfers: 'No transfer orders match these filters.',
    newTransferTitle: 'New transfer order',
    chooseLocation: 'Select a location',
    submitTransfer: 'Add order',
    validationError: 'Enter a material, origin, destination, and valid quantity. The origin and destination must differ.',
    inventoryTitle: 'Inventory and locations',
    sku: 'Material code',
    onHand: 'On hand',
    safetyStock: 'Safety stock',
    location: 'Storage location',
    stockNormal: 'Healthy',
    stockLow: 'Replenishment needed',
    vehiclesTitle: 'Material-handling equipment',
    vehicleId: 'Vehicle',
    vehicleLocation: 'Current location',
    battery: 'Battery',
    vehicleWorking: 'Operating',
    vehicleCharging: 'Charging',
    vehicleMaintenance: 'Maintenance',
    integrationTitle: 'System components and integration',
    integrationDescription: 'Core connections between planning, warehouse, and material-handling controls.',
    erpRole: 'Procurement, receiving, and shipping data',
    mesRole: 'Production orders and line-side requests',
    wmsRole: 'Inventory, locations, and warehouse movements',
    wcsRole: 'Transfer dispatch and route control',
    equipmentRole: 'AGVs, forklifts, and conveyors',
    locationReceiving: 'Receiving dock',
    locationRawWarehouse: 'Raw material warehouse',
    locationLineOne: 'Assembly line 1',
    locationLineTwo: 'Assembly line 2',
    locationPackaging: 'Packaging',
    locationFinishedWarehouse: 'Finished-goods warehouse',
    locationShipping: 'Shipping dock',
  },
}

const copy = computed(() => copyByLanguage[props.language])
const transfers = ref([
  {
    id: 'MOVE-2504',
    material: '모터 코어',
    quantity: 60,
    origin: 'locationReceiving',
    destination: 'locationRawWarehouse',
    priority: 'high',
    status: 'moving',
    vehicle: 'AGV-02',
    flowPoint: 'inbound',
  },
  {
    id: 'MOVE-2503',
    material: '모터 하우징',
    quantity: 24,
    origin: 'locationRawWarehouse',
    destination: 'locationLineOne',
    priority: 'urgent',
    status: 'moving',
    vehicle: 'AGV-03',
    flowPoint: 'lineSupply',
  },
  {
    id: 'MOVE-2502',
    material: '제어 모듈',
    quantity: 12,
    origin: 'locationRawWarehouse',
    destination: 'locationLineTwo',
    priority: 'high',
    status: 'queued',
    vehicle: 'unassigned',
    flowPoint: 'storage',
  },
  {
    id: 'MOVE-2501',
    material: '완제품 KIT-400',
    quantity: 40,
    origin: 'locationPackaging',
    destination: 'locationFinishedWarehouse',
    priority: 'normal',
    status: 'done',
    vehicle: 'AGV-01',
    flowPoint: 'finishedGoods',
  },
  {
    id: 'MOVE-2500',
    material: '포장 완제품',
    quantity: 18,
    origin: 'locationFinishedWarehouse',
    destination: 'locationShipping',
    priority: 'normal',
    status: 'queued',
    vehicle: 'unassigned',
    flowPoint: 'shipping',
  },
])

const inventory = ref([
  { sku: 'MAT-011', material: '모터 코어', onHand: 72, safetyStock: 100, location: 'RM-A-02' },
  { sku: 'MAT-023', material: '제어 모듈', onHand: 320, safetyStock: 120, location: 'RM-B-11' },
  { sku: 'MAT-041', material: '완충 포장재', onHand: 45, safetyStock: 60, location: 'PK-02-04' },
  { sku: 'FG-400', material: '기어 키트', onHand: 210, safetyStock: 80, location: 'FG-C-03' },
])

const vehicles = [
  { id: 'AGV-01', location: 'locationFinishedWarehouse', status: 'working', battery: 86 },
  { id: 'AGV-02', location: 'locationReceiving', status: 'working', battery: 63 },
  { id: 'AGV-03', location: 'locationLineOne', status: 'charging', battery: 28 },
  { id: 'AGV-04', location: 'locationRawWarehouse', status: 'maintenance', battery: 0 },
]

const searchQuery = ref('')
const statusFilter = ref('all')
const showTransferForm = ref(false)
const formError = ref('')
const transferDraft = reactive({
  material: '',
  quantity: 1,
  origin: 'locationRawWarehouse',
  destination: 'locationLineOne',
  priority: 'normal',
})
let nextTransferNumber = 2505

const locations = computed(() => [
  'locationReceiving',
  'locationRawWarehouse',
  'locationLineOne',
  'locationLineTwo',
  'locationPackaging',
  'locationFinishedWarehouse',
  'locationShipping',
].map((key) => ({ key, label: copy.value[key] })))

const openOrderCount = computed(() => transfers.value.filter((order) => order.status !== 'done').length)
const queuedOrderCount = computed(() => transfers.value.filter((order) => order.status === 'queued').length)
const movingOrderCount = computed(() => transfers.value.filter((order) => order.status === 'moving').length)
const lowStockCount = computed(() => inventory.value.filter((item) => item.onHand < item.safetyStock).length)
const operatingVehicleCount = computed(() => vehicles.filter((vehicle) => vehicle.status === 'working').length)

const metrics = computed(() => [
  { label: copy.value.openOrders, value: openOrderCount.value, tone: 'blue' },
  { label: copy.value.queuedOrders, value: queuedOrderCount.value, tone: 'amber' },
  { label: copy.value.movingOrders, value: movingOrderCount.value, tone: 'teal' },
  { label: copy.value.lowStockItems, value: lowStockCount.value, tone: lowStockCount.value ? 'red' : 'green' },
  { label: copy.value.operatingVehicles, value: `${operatingVehicleCount.value}/${vehicles.length}`, tone: 'violet' },
])

const flowStages = computed(() => [
  { label: copy.value.inbound, point: 'inbound' },
  { label: copy.value.storage, point: 'storage' },
  { label: copy.value.lineSupply, point: 'lineSupply' },
  { label: copy.value.finishedGoods, point: 'finishedGoods' },
  { label: copy.value.shipping, point: 'shipping' },
].map((stage) => ({
  ...stage,
  count: transfers.value.filter((order) => order.flowPoint === stage.point && order.status !== 'done').length,
})))

const visibleTransfers = computed(() => {
  const query = searchQuery.value.trim().toLocaleLowerCase()
  return transfers.value.filter((order) => {
    const matchesStatus = statusFilter.value === 'all' || order.status === statusFilter.value
    const searchableValues = [
      order.id,
      order.material,
      copy.value[order.origin],
      copy.value[order.destination],
    ]
    const matchesQuery = !query || searchableValues.some((value) => value.toLocaleLowerCase().includes(query))
    return matchesStatus && matchesQuery
  })
})

const integrationComponents = computed(() => [
  { name: 'ERP', role: copy.value.erpRole },
  { name: 'MES', role: copy.value.mesRole },
  { name: 'WMS', role: copy.value.wmsRole, primary: true },
  { name: 'WCS', role: copy.value.wcsRole },
  { name: 'AGV / PLC', role: copy.value.equipmentRole },
])

function locationLabel(key) {
  return copy.value[key] || key
}

function orderStatusLabel(status) {
  return copy.value[`status${status[0].toUpperCase()}${status.slice(1)}`]
}

function priorityLabel(priority) {
  return copy.value[`priority${priority[0].toUpperCase()}${priority.slice(1)}`]
}

function vehicleStatusLabel(status) {
  return copy.value[`vehicle${status[0].toUpperCase()}${status.slice(1)}`]
}

function stockPercent(item) {
  return Math.min(100, Math.round((item.onHand / item.safetyStock) * 100))
}

function createTransfer() {
  const quantity = Number(transferDraft.quantity)
  if (
    !transferDraft.material.trim()
    || !transferDraft.origin
    || !transferDraft.destination
    || transferDraft.origin === transferDraft.destination
    || !Number.isInteger(quantity)
    || quantity < 1
  ) {
    formError.value = copy.value.validationError
    return
  }

  const flowPoint = transferDraft.destination === 'locationRawWarehouse'
    ? 'inbound'
    : transferDraft.destination === 'locationLineOne' || transferDraft.destination === 'locationLineTwo'
      ? 'lineSupply'
      : transferDraft.destination === 'locationFinishedWarehouse'
        ? 'finishedGoods'
        : 'shipping'

  transfers.value.unshift({
    id: `MOVE-${nextTransferNumber++}`,
    material: transferDraft.material.trim(),
    quantity,
    origin: transferDraft.origin,
    destination: transferDraft.destination,
    priority: transferDraft.priority,
    status: 'queued',
    vehicle: 'unassigned',
    flowPoint,
  })
  statusFilter.value = 'all'
  searchQuery.value = ''
  transferDraft.material = ''
  transferDraft.quantity = 1
  formError.value = ''
  showTransferForm.value = false
}
</script>

<template>
  <section class="logistics-workspace" :aria-label="copy.title">
    <header class="logistics-workspace-heading">
      <div>
        <h2>{{ copy.title }}</h2>
        <p>{{ copy.description }}</p>
      </div>
      <span class="logistics-sample-note">{{ copy.sample }}</span>
    </header>

    <section class="logistics-metrics" :aria-label="copy.overview">
      <article
        v-for="metric in metrics"
        :key="metric.label"
        :class="['logistics-metric', `metric-${metric.tone}`]"
      >
        <span>{{ metric.label }}</span>
        <strong>{{ metric.value }}</strong>
      </article>
    </section>

    <section class="logistics-card logistics-flow-card">
      <div class="logistics-card-heading">
        <div>
          <h3>{{ copy.flowTitle }}</h3>
          <p>{{ copy.flowDescription }}</p>
        </div>
      </div>
      <ol class="logistics-flow">
        <li v-for="(stage, index) in flowStages" :key="stage.point">
          <span class="flow-index">0{{ index + 1 }}</span>
          <strong>{{ stage.label }}</strong>
          <span class="flow-queue">{{ stage.count }} {{ copy.waiting }}</span>
        </li>
      </ol>
    </section>

    <div class="logistics-primary-grid">
      <section class="logistics-card">
        <div class="logistics-card-heading">
          <div>
            <h3>{{ copy.transfersTitle }}</h3>
            <p>{{ openOrderCount }} {{ copy.openOrders }}</p>
          </div>
          <button
            class="logistics-button logistics-button-primary"
            type="button"
            :aria-expanded="showTransferForm"
            @click="showTransferForm = !showTransferForm; formError = ''"
          >
            {{ showTransferForm ? copy.hideForm : copy.createTransfer }}
          </button>
        </div>

        <form v-if="showTransferForm" class="logistics-transfer-form" @submit.prevent="createTransfer">
          <h4>{{ copy.newTransferTitle }}</h4>
          <label>
            {{ copy.material }}
            <input v-model.trim="transferDraft.material" maxlength="80" required>
          </label>
          <label>
            {{ copy.quantity }}
            <input v-model.number="transferDraft.quantity" type="number" min="1" max="100000" required>
          </label>
          <label>
            {{ copy.origin }}
            <select v-model="transferDraft.origin" required>
              <option v-for="location in locations" :key="location.key" :value="location.key">{{ location.label }}</option>
            </select>
          </label>
          <label>
            {{ copy.destination }}
            <select v-model="transferDraft.destination" required>
              <option v-for="location in locations" :key="location.key" :value="location.key">{{ location.label }}</option>
            </select>
          </label>
          <label>
            {{ copy.priority }}
            <select v-model="transferDraft.priority">
              <option value="urgent">{{ copy.priorityUrgent }}</option>
              <option value="high">{{ copy.priorityHigh }}</option>
              <option value="normal">{{ copy.priorityNormal }}</option>
            </select>
          </label>
          <p v-if="formError" class="logistics-form-error" role="alert">{{ formError }}</p>
          <button class="logistics-button logistics-button-primary" type="submit">{{ copy.submitTransfer }}</button>
        </form>

        <div class="logistics-table-tools">
          <input
            v-model="searchQuery"
            type="search"
            :placeholder="copy.searchPlaceholder"
            :aria-label="copy.searchPlaceholder"
          >
          <label>
            <span class="sr-only">{{ copy.statusFilter }}</span>
            <select v-model="statusFilter" :aria-label="copy.statusFilter">
              <option value="all">{{ copy.allStatuses }}</option>
              <option value="queued">{{ copy.statusQueued }}</option>
              <option value="moving">{{ copy.statusMoving }}</option>
              <option value="done">{{ copy.statusDone }}</option>
            </select>
          </label>
        </div>

        <div class="logistics-table-wrap">
          <table class="logistics-table transfer-table">
            <thead>
              <tr>
                <th>{{ copy.taskId }}</th>
                <th>{{ copy.material }}</th>
                <th>{{ copy.quantity }}</th>
                <th>{{ copy.origin }} → {{ copy.destination }}</th>
                <th>{{ copy.priority }}</th>
                <th>{{ copy.status }}</th>
                <th>{{ copy.vehicle }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="order in visibleTransfers" :key="order.id">
                <td><strong>{{ order.id }}</strong></td>
                <td>{{ order.material }}</td>
                <td>{{ order.quantity }}</td>
                <td>
                  <span>{{ locationLabel(order.origin) }}</span>
                  <small class="logistics-route-destination">{{ locationLabel(order.destination) }}</small>
                </td>
                <td>{{ priorityLabel(order.priority) }}</td>
                <td><span :class="['logistics-status', `status-${order.status}`]">{{ orderStatusLabel(order.status) }}</span></td>
                <td>{{ order.vehicle === 'unassigned' ? copy.unassigned : order.vehicle }}</td>
              </tr>
              <tr v-if="visibleTransfers.length === 0">
                <td class="logistics-empty-state" colspan="7">{{ copy.noTransfers }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="logistics-card">
        <div class="logistics-card-heading">
          <div>
            <h3>{{ copy.inventoryTitle }}</h3>
            <p>{{ lowStockCount }} {{ copy.lowStockItems }}</p>
          </div>
        </div>
        <div class="logistics-table-wrap">
          <table class="logistics-table">
            <thead>
              <tr>
                <th>{{ copy.sku }} / {{ copy.material }}</th>
                <th>{{ copy.onHand }} / {{ copy.safetyStock }}</th>
                <th>{{ copy.location }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in inventory" :key="item.sku">
                <td>
                  <strong>{{ item.material }}</strong>
                  <small class="logistics-subvalue">{{ item.sku }}</small>
                </td>
                <td>
                  <span :class="{ 'logistics-stock-low': item.onHand < item.safetyStock }">
                    {{ item.onHand }} / {{ item.safetyStock }}
                  </span>
                  <span class="logistics-stock-track">
                    <i :class="{ low: item.onHand < item.safetyStock }" :style="{ width: `${stockPercent(item)}%` }"></i>
                  </span>
                  <small>{{ item.onHand < item.safetyStock ? copy.stockLow : copy.stockNormal }}</small>
                </td>
                <td>{{ item.location }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>

    <InventoryProductionAnalysis :language="language" />

    <div class="logistics-secondary-grid">
      <section class="logistics-card">
        <div class="logistics-card-heading">
          <div>
            <h3>{{ copy.vehiclesTitle }}</h3>
            <p>{{ operatingVehicleCount }} / {{ vehicles.length }}</p>
          </div>
        </div>
        <div class="logistics-vehicle-list">
          <article v-for="vehicle in vehicles" :key="vehicle.id" class="logistics-vehicle">
            <div class="logistics-vehicle-main">
              <strong>{{ vehicle.id }}</strong>
              <span :class="['logistics-status', `vehicle-${vehicle.status}`]">{{ vehicleStatusLabel(vehicle.status) }}</span>
            </div>
            <span class="logistics-vehicle-location">{{ locationLabel(vehicle.location) }}</span>
            <div class="logistics-battery">
              <span>{{ copy.battery }}</span>
              <div><i :class="{ low: vehicle.battery < 30 }" :style="{ width: `${vehicle.battery}%` }"></i></div>
              <strong>{{ vehicle.battery }}%</strong>
            </div>
          </article>
        </div>
      </section>

      <section class="logistics-card logistics-integration-card">
        <div class="logistics-card-heading">
          <div>
            <h3>{{ copy.integrationTitle }}</h3>
            <p>{{ copy.integrationDescription }}</p>
          </div>
        </div>
        <div class="logistics-integration-flow">
          <template v-for="(component, index) in integrationComponents" :key="component.name">
            <article :class="['logistics-system-node', { primary: component.primary }]">
              <strong>{{ component.name }}</strong>
              <span>{{ component.role }}</span>
            </article>
            <span v-if="index < integrationComponents.length - 1" class="integration-arrow" aria-hidden="true">→</span>
          </template>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.logistics-workspace {
  display: grid;
  gap: 16px;
  margin-top: 20px;
  color: #172033;
}

.logistics-workspace-heading,
.logistics-card-heading,
.logistics-vehicle-main,
.logistics-battery {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.logistics-workspace-heading {
  align-items: flex-end;
  margin-bottom: 2px;
}

.logistics-workspace-heading h2 {
  margin: 0;
  font-size: clamp(20px, 3vw, 26px);
  letter-spacing: -0.035em;
}

.logistics-workspace-heading p,
.logistics-sample-note,
.logistics-card-heading p {
  margin: 7px 0 0;
  color: #758096;
  font-size: 12px;
  line-height: 1.65;
}

.logistics-sample-note {
  flex: none;
  margin: 0;
}

.logistics-metrics {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}

.logistics-metric,
.logistics-card {
  min-width: 0;
  border: 1px solid #e5eaf2;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 4px 14px rgba(30, 50, 80, 0.045);
}

.logistics-metric {
  display: grid;
  gap: 10px;
  min-height: 104px;
  align-content: space-between;
  padding: 17px;
  border-top: 3px solid #3b82f6;
}

.logistics-metric span {
  color: #758096;
  font-size: 12px;
}

.logistics-metric strong {
  color: #263248;
  font-size: 26px;
  font-variant-numeric: tabular-nums;
}

.metric-amber { border-top-color: #f59e0b; }
.metric-teal { border-top-color: #14b8a6; }
.metric-red { border-top-color: #ef4444; }
.metric-green { border-top-color: #22a06b; }
.metric-violet { border-top-color: #8b5cf6; }

.logistics-card {
  padding: 20px;
}

.logistics-card-heading {
  align-items: flex-start;
  margin-bottom: 17px;
}

.logistics-card-heading h3 {
  margin: 0;
  color: #263248;
  font-size: 15px;
  letter-spacing: -0.02em;
}

.logistics-card-heading p {
  margin-top: 5px;
}

.logistics-flow-card {
  overflow: hidden;
}

.logistics-flow {
  display: grid;
  grid-template-columns: repeat(5, minmax(120px, 1fr));
  gap: 0;
  margin: 0;
  padding: 0;
  list-style: none;
}

.logistics-flow li {
  position: relative;
  display: grid;
  min-height: 108px;
  align-content: space-between;
  gap: 10px;
  padding: 14px 18px;
  border: 1px solid #e8edf4;
  background: #fbfcfe;
}

.logistics-flow li + li {
  border-left: 0;
}

.logistics-flow li:first-child {
  border-radius: 8px 0 0 8px;
}

.logistics-flow li:last-child {
  border-radius: 0 8px 8px 0;
}

.flow-index {
  color: #9aa5b5;
  font-size: 10px;
  font-weight: 700;
}

.logistics-flow strong {
  color: #334155;
  font-size: 13px;
}

.flow-queue {
  color: #2563eb;
  font-size: 11px;
  font-weight: 600;
}

.logistics-primary-grid,
.logistics-secondary-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(360px, 1fr);
  align-items: stretch;
  gap: 14px;
}

.logistics-button {
  display: inline-flex;
  min-height: 36px;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border: 1px solid #d5deeb;
  border-radius: 6px;
  background: #fff;
  color: #344158;
  font: inherit;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.logistics-button:hover {
  background: #f6f8fb;
}

.logistics-button-primary {
  border-color: #2563eb;
  background: #2563eb;
  color: #fff;
}

.logistics-button-primary:hover {
  border-color: #1d4ed8;
  background: #1d4ed8;
}

.logistics-transfer-form {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  align-items: end;
  gap: 10px;
  margin-bottom: 16px;
  padding: 14px;
  border: 1px solid #dbe5f2;
  border-radius: 8px;
  background: #f8fafc;
}

.logistics-transfer-form h4 {
  grid-column: 1 / -1;
  margin: 0;
  color: #263248;
  font-size: 13px;
}

.logistics-transfer-form label {
  display: grid;
  gap: 6px;
  color: #647086;
  font-size: 11px;
}

.logistics-transfer-form input,
.logistics-transfer-form select,
.logistics-table-tools input,
.logistics-table-tools select {
  width: 100%;
  min-width: 0;
  min-height: 36px;
  padding: 0 9px;
  border: 1px solid #dfe5ee;
  border-radius: 6px;
  background: #fff;
  color: #263248;
  font: inherit;
  font-size: 12px;
}

.logistics-transfer-form .logistics-button,
.logistics-form-error {
  grid-column: 1 / -1;
}

.logistics-form-error {
  margin: 0;
  color: #b42318;
  font-size: 12px;
}

.logistics-table-tools {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin: 0 0 12px;
}

.logistics-table-tools input {
  max-width: 260px;
}

.logistics-table-tools select {
  width: auto;
  min-width: 130px;
}

.logistics-table-wrap {
  overflow-x: auto;
}

.logistics-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

.transfer-table {
  min-width: 760px;
}

.logistics-table th {
  padding: 0 9px 10px;
  color: #8791a3;
  font-size: 10px;
  font-weight: 600;
  white-space: nowrap;
}

.logistics-table td {
  padding: 11px 9px;
  border-top: 1px solid #eef1f5;
  color: #536076;
  font-size: 11px;
  vertical-align: middle;
}

.logistics-table td strong {
  color: #344158;
  font-weight: 650;
}

.logistics-table td small,
.logistics-subvalue,
.logistics-route-destination {
  display: block;
  margin-top: 4px;
  color: #929bad;
  font-size: 10px;
}

.logistics-route-destination::before {
  content: "↓ ";
  color: #a7b0be;
}

.logistics-status {
  display: inline-flex;
  align-items: center;
  min-height: 23px;
  padding: 0 8px;
  border-radius: 999px;
  background: #f1f5f9;
  color: #475569;
  font-size: 10px;
  font-weight: 650;
  white-space: nowrap;
}

.status-queued { background: #fff7ed; color: #c2410c; }
.status-moving { background: #eff6ff; color: #1d4ed8; }
.status-done { background: #ecfdf3; color: #067647; }
.vehicle-working { background: #ecfdf3; color: #067647; }
.vehicle-charging { background: #fffaeb; color: #b54708; }
.vehicle-maintenance { background: #fef3f2; color: #b42318; }

.logistics-empty-state {
  padding: 24px !important;
  color: #8791a3 !important;
  text-align: center;
}

.logistics-stock-low {
  color: #b42318;
  font-weight: 700;
}

.logistics-stock-track,
.logistics-battery > div {
  display: block;
  height: 6px;
  overflow: hidden;
  margin-top: 7px;
  border-radius: 999px;
  background: #edf1f7;
}

.logistics-stock-track i,
.logistics-battery i {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #22a06b;
}

.logistics-stock-track i.low,
.logistics-battery i.low {
  background: #ef4444;
}

.logistics-vehicle-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.logistics-vehicle {
  min-width: 0;
  padding: 12px;
  border: 1px solid #edf0f5;
  border-radius: 8px;
}

.logistics-integration-card {
  display: flex;
  flex-direction: column;
}

.logistics-integration-card .logistics-card-heading {
  margin-bottom: 0;
}

.logistics-vehicle-main strong {
  color: #344158;
  font-size: 12px;
}

.logistics-vehicle-location {
  display: block;
  margin-top: 9px;
  color: #758096;
  font-size: 11px;
}

.logistics-battery {
  display: grid;
  grid-template-columns: auto minmax(45px, 1fr) auto;
  gap: 7px;
  margin-top: 10px;
  color: #8791a3;
  font-size: 10px;
}

.logistics-battery > div {
  margin: 0;
}

.logistics-battery strong {
  color: #536076;
  font-size: 10px;
}

.logistics-integration-flow {
  display: flex;
  align-items: stretch;
  gap: 7px;
  margin-block: auto;
}

.logistics-system-node {
  display: grid;
  flex: 1;
  min-width: 0;
  align-content: center;
  gap: 7px;
  padding: 12px 9px;
  border: 1px solid #e5eaf2;
  border-radius: 8px;
  background: #fbfcfe;
}

.logistics-system-node.primary {
  border-color: #bfdbfe;
  background: #eff6ff;
}

.logistics-system-node strong {
  color: #263248;
  font-size: 12px;
}

.logistics-system-node span {
  color: #758096;
  font-size: 10px;
  line-height: 1.5;
}

.integration-arrow {
  display: grid;
  flex: none;
  align-content: center;
  color: #9aa5b5;
  font-size: 15px;
}

@media (max-width: 1100px) {
  .logistics-metrics {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .logistics-primary-grid,
  .logistics-secondary-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 720px) {
  .logistics-workspace-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .logistics-flow {
    grid-template-columns: repeat(5, minmax(145px, 1fr));
    overflow-x: auto;
  }

  .logistics-transfer-form {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .logistics-transfer-form label:first-of-type {
    grid-column: 1 / -1;
  }

  .logistics-integration-flow {
    display: grid;
    grid-template-columns: 1fr auto 1fr;
  }
}

@media (max-width: 480px) {
  .logistics-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .logistics-card {
    padding: 15px;
  }

  .logistics-card-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .logistics-vehicle-list {
    grid-template-columns: minmax(0, 1fr);
  }

  .logistics-integration-flow {
    grid-template-columns: minmax(0, 1fr);
  }

  .integration-arrow {
    justify-content: center;
    transform: rotate(90deg);
  }
}
</style>
