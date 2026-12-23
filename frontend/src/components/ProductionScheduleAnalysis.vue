<script setup>
import { computed, ref } from 'vue'

const props = defineProps({ language: { type: String, required: true } })
const copy = computed(() => props.language === 'en' ? {
  title: 'Production schedule analysis', sample: 'Example · Motor production',
  quantity: 'Order quantity', machines: 'Assembly machines', start: 'Start', due: 'Due today',
  setup: 'Setup', assembly: 'Assembly', inspection: 'Inspection',
  finish: 'Estimated finish', duration: 'Total time', early: 'Time to spare', late: 'Delay',
  minutes: ' min', day: 'd', limit: 'Maximum order by deadline', units: ' units',
  invalid: 'Enter 1–10,000 units and 1–50 machines as whole numbers. Set the deadline after the start on the same day.',
  note: 'Setup takes 20 min. Each machine assembles one motor every 3 min in parallel. One station then inspects the full batch at 1 min per motor. No breaks.',
} : {
  title: '생산 일정 분석', sample: '예시 · 모터 생산',
  quantity: '주문 수량(개)', machines: '조립 설비(대)', start: '작업 시작', due: '당일 납기',
  setup: '작업 준비', assembly: '조립', inspection: '검사',
  finish: '예상 완료', duration: '총 소요 시간', early: '납기 여유', late: '납기 지연',
  minutes: '분', day: '일', limit: '납기 내 최대 생산량', units: '개',
  invalid: '수량은 1~10,000개, 설비는 1~50대 사이의 정수로 입력하고 납기는 당일 시작 시각 이후로 설정하세요.',
  note: '준비 20분 후 설비마다 모터 1개를 3분에 조립합니다. 전체 수량을 조립한 뒤 검사 설비 1대로 개당 1분씩 검사하며 휴식 시간은 제외합니다.',
})
const quantity = ref(120)
const machines = ref(1)
const start = ref('08:00')
const due = ref('17:00')

function minutes(time) {
  const [h, m] = time.split(':').map(Number)
  return h * 60 + m
}

function clock(value) {
  const days = Math.floor(value / 1440)
  const time = [Math.floor(value / 60) % 24, value % 60].map((n) => String(n).padStart(2, '0')).join(':')
  return days ? `+${days}${copy.value.day} ${time}` : time
}

const plan = computed(() => {
  const count = quantity.value
  const lines = machines.value
  const begin = minutes(start.value)
  const available = minutes(due.value) - begin
  if (!Number.isInteger(count) || count < 1 || count > 10000
    || !Number.isInteger(lines) || lines < 1 || lines > 50 || !(available > 0)) return null

  const setup = 20
  const assembly = Math.ceil(count / lines) * 3
  const duration = setup + assembly + count
  // A full parallel round costs three assembly minutes plus one inspection minute per motor.
  const budget = Math.max(0, available - setup)
  const capacity = Math.floor(budget / (3 + lines)) * lines + Math.max(0, budget % (3 + lines) - 3)
  const steps = [
    { key: 'setup', from: 0, to: setup },
    { key: 'assembly', from: setup, to: setup + assembly },
    { key: 'inspection', from: setup + assembly, to: duration },
  ]
  return { begin, duration, capacity, steps, slack: available - duration }
})
</script>

<template>
  <section class="schedule" :aria-label="copy.title">
    <header><h3>{{ copy.title }}</h3><span>{{ copy.sample }}</span></header>
    <div class="inputs">
      <label>{{ copy.quantity }}<input v-model.number="quantity" type="number" min="1" max="10000" required></label>
      <label>{{ copy.machines }}<input v-model.number="machines" type="number" min="1" max="50" required></label>
      <label>{{ copy.start }}<input v-model="start" type="time" required></label>
      <label>{{ copy.due }}<input v-model="due" type="time" required></label>
    </div>
    <p v-if="!plan" class="late" role="alert">{{ copy.invalid }}</p>
    <template v-else>
      <div class="metrics" aria-live="polite">
        <div>{{ copy.finish }}<strong>{{ clock(plan.begin + plan.duration) }}</strong></div>
        <div>{{ copy.duration }}<strong>{{ plan.duration }}{{ copy.minutes }}</strong></div>
        <div>{{ copy.limit }}<strong>{{ plan.capacity }}{{ copy.units }}</strong></div>
        <div :class="plan.slack < 0 ? 'late' : 'early'">
          {{ plan.slack < 0 ? copy.late : copy.early }}
          <strong>{{ Math.abs(plan.slack) }}{{ copy.minutes }}</strong>
        </div>
      </div>
      <div v-for="step in plan.steps" :key="step.key" class="operation">
        <b>{{ copy[step.key] }}</b>
        <div class="track">
          <i :class="step.key" :style="{
            left: step.from / plan.duration * 100 + '%',
            width: (step.to - step.from) / plan.duration * 100 + '%',
          }"></i>
        </div>
        <span>{{ clock(plan.begin + step.from) }} – {{ clock(plan.begin + step.to) }}</span>
        <b>{{ step.to - step.from }}{{ copy.minutes }}</b>
      </div>
    </template>
    <p>{{ copy.note }}</p>
  </section>
</template>

<style scoped>
.schedule { container-type: inline-size; min-width: 0; padding: 16px; border: 1px solid var(--ax-border, #e4eaf2); border-radius: 12px; color: var(--ax-body, #52627a); background: var(--ax-panel, #fff); font-size: 12px; font-variant-numeric: tabular-nums; }
header { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px; }
h3 { margin: 0; color: var(--ax-text, #172033); font-size: 18px; }
.inputs, .metrics { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin: 14px 0; }
label { display: grid; gap: 5px; min-width: 0; }
input { width: 100%; min-width: 0; height: 34px; padding: 0 8px; color: var(--ax-text, #172033); background: var(--ax-field, white); border: 1px solid var(--ax-control, #cbd5e1); border-radius: 5px; font: inherit; }
.metrics div { background: var(--ax-inset, #f3f7fb); padding: 10px; border-radius: 6px; }
.metrics .late, .late { color: var(--ax-bad, #ab3029); background: var(--ax-bad-bg, #fff1f1); }
.metrics .early { color: var(--ax-good, #11754e); background: var(--ax-good-bg, #e7f8ef); }
strong { display: block; margin-top: 5px; font-size: 16px; }
.operation { display: grid; grid-template-columns: 78px 1fr auto 72px; align-items: center; gap: 12px; margin-top: 10px; }
.operation b:last-child { text-align: right; }
.track { position: relative; height: 12px; border-radius: 3px; background: var(--ax-track, #edf2f8); overflow: hidden; }
i { position: absolute; height: 100%; border-radius: inherit; min-width: 1px; }
.setup { background: #f59e0b; }
.assembly { background: #4f83bd; }
.inspection { background: #299c91; }
p { margin: 14px 0 0; line-height: 1.65; }
@container (max-width: 560px) {
  .inputs, .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .operation { grid-template-columns: auto 1fr auto; gap: 6px; }
  .operation span { text-align: center; }
  .track { grid-column: 1 / -1; grid-row: 2; }
  input { padding: 0 3px; }
}
</style>
