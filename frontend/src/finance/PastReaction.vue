<script setup>
// 한 이벤트의 과거 주가 반응: 사례 수, 시장보다 오른 비율, 중간값과 흔한 범위(가운데 50%).
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  stats: { type: Object, default: null },
  mine: { type: Number, default: null },
  t: { type: Function, required: true },
})

const LIMIT = 30
const pct = (value, sign = true) => (value == null ? '–' : `${sign && value > 0 ? '+' : ''}${value.toFixed(1)}%`)
const x = (value) => 50 + (Math.max(-LIMIT, Math.min(LIMIT, value)) / LIMIT) * 50
const bar = computed(() => (props.stats ? { left: x(props.stats.p25), width: x(props.stats.p75) - x(props.stats.p25), dot: x(props.stats.median) } : null))
</script>

<template>
  <article class="past">
    <p class="past-name">{{ name }}</p>
    <template v-if="stats">
      <p class="past-big">
        <strong>{{ pct(stats.up, false) }}</strong>
        <span>{{ t('upShare') }} · {{ stats.n.toLocaleString() }}{{ t('cases') }}</span>
      </p>
      <div class="past-range" role="img" :aria-label="`${t('median')} ${pct(stats.median)}, ${t('range')} ${pct(stats.p25)} ~ ${pct(stats.p75)}`">
        <span class="zero"></span>
        <span class="band" :style="{ left: `${bar.left}%`, width: `${bar.width}%` }"></span>
        <span class="dot" :style="{ left: `${bar.dot}%` }"></span>
        <span v-if="mine != null" class="me" :style="{ left: `${x(mine)}%` }" :title="`${t('thisCompany')} ${pct(mine)}`"></span>
        <span class="tick left">-{{ LIMIT }}%</span>
        <span class="tick mid">0</span>
        <span class="tick right">+{{ LIMIT }}%</span>
      </div>
      <dl>
        <dt>{{ t('median') }}</dt><dd>{{ pct(stats.median) }}</dd>
        <template v-if="mine != null">
          <dt>{{ t('thisCompany') }}</dt><dd>{{ pct(mine) }}</dd>
        </template>
        <dt>{{ t('range') }}</dt><dd>{{ pct(stats.p25) }} ~ {{ pct(stats.p75) }}</dd>
        <dt>{{ t('before') }}</dt><dd>{{ pct(stats.pre) }}</dd>
        <template v-if="stats.hit">
          <dt>{{ t('hit') }}</dt><dd>{{ pct(stats.hit.rate, false) }} ({{ stats.hit.n }}{{ t('cases') }})</dd>
        </template>
      </dl>
      <p v-if="stats.n < 30" class="past-note">{{ t('fewCases') }}</p>
    </template>
    <p v-else class="past-note">{{ t('statsPending') }}</p>
  </article>
</template>

<style scoped>
.past {
  padding: 18px 20px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
}

.past p,
.past dl {
  margin: 0;
}

.past-name {
  color: rgba(255, 255, 255, 0.62);
  font-size: 13px;
  font-weight: 700;
}

.past-big {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 4px 10px;
  margin-top: 8px !important;
}

.past-big strong {
  font-size: 34px;
  letter-spacing: -0.03em;
}

.past-big span {
  color: rgba(255, 255, 255, 0.62);
  font-size: 13px;
}

.past-range {
  position: relative;
  height: 40px;
  margin: 14px 0 6px;
}

.past-range span {
  position: absolute;
}

.zero {
  top: 0;
  left: 50%;
  width: 1px;
  height: 22px;
  background: rgba(255, 255, 255, 0.4);
}

.band {
  top: 7px;
  height: 8px;
  border-radius: 4px;
  background: rgba(74, 222, 128, 0.45);
}

.dot {
  top: 3px;
  width: 16px;
  height: 16px;
  margin-left: -8px;
  border: 2px solid #10151b;
  border-radius: 50%;
  background: #fff;
}

.me {
  top: 0;
  width: 3px;
  height: 22px;
  margin-left: -1px;
  border-radius: 2px;
  background: #fbbf24;
}

.tick {
  top: 24px;
  color: rgba(255, 255, 255, 0.45);
  font-size: 11px;
}

.tick.left { left: 0; }
.tick.mid { left: 50%; transform: translateX(-50%); }
.tick.right { right: 0; }

dl {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 4px 14px;
  font-size: 14px;
}

dt {
  color: rgba(255, 255, 255, 0.62);
}

dd {
  margin: 0;
}

.past-note {
  margin-top: 10px !important;
  color: rgba(255, 255, 255, 0.55);
  font-size: 13px;
}
</style>
