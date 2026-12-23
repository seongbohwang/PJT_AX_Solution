<script setup>
// 주요 항목 하나: 무슨 뜻인지, 그 뒤 이 회사 주가가 어떻게 움직였는지, 다른 회사들은 어땠는지, 사업보고서 어디를 보면 되는지.
import { computed, ref } from 'vue'
import PastReaction from './PastReaction.vue'

const props = defineProps({
  item: { type: Object, required: true },
  report: { type: String, default: null },
  t: { type: Function, required: true },
})

const openQuotes = ref(false)
const pct = (value) => (value == null ? props.t('notYet') : `${value > 0 ? '+' : ''}${value.toFixed(1)}%`)
// 주가가 전혀 움직이지 않은 기간(거래정지)은 지수만 움직인 값이라 시장 대비를 보여 주지 않는다.
const gapOf = (raw, gap) => (still.value && raw === 0 ? null : gap)
const pctGap = (raw, gap) => (still.value && raw === 0 ? '–' : pct(gap))
const tone = (value) => (value == null ? '' : value > 0 ? 'up' : value < 0 ? 'down' : '')
const rows = computed(() => {
  const mine = props.item.mine
  if (!mine) return []
  return [1, 5, 20].map((day) => ({ day, raw: mine[`raw${day}`], gap: mine[`d${day}`] }))
})
const still = computed(() => rows.value.length > 0 && rows.value.every((row) => row.raw == null || row.raw === 0))
const preNote = computed(() => {
  const mine = props.item.mine
  if (still.value || mine?.dPre == null || mine?.d20 == null) return ''
  if (Math.abs(mine.dPre) >= 5 && Math.sign(mine.dPre) === Math.sign(mine.d20)) return props.t('preSame')
  return ''
})
const sameReport = computed(() => ['수익성', '재무 안정성'].includes(props.item.area))
const quotes = computed(() => props.item.check?.quotes ?? [])
</script>

<template>
  <article :class="['card', item.level]">
    <header class="head">
      <span class="area">{{ item.area }}</span>
      <span class="level">{{ t('levels')[item.level] }}</span>
    </header>

    <div class="body">
      <section class="col">
        <h4>{{ t('meaning') }}</h4>
        <p class="line">{{ item.line }}</p>
        <p v-if="item.detail" class="detail">{{ item.detail }}</p>
        <a v-if="item.url" class="link" :href="item.url" target="_blank" rel="noopener">{{ t('source') }} ↗</a>
      </section>

      <section class="col">
        <h4>{{ t('mine') }}</h4>
        <template v-if="item.mine">
          <p class="note">{{ t('mineLead').replace('{date}', item.mine.date) }}</p>
          <table class="moves">
            <thead>
              <tr><th scope="col">{{ t('period') }}</th><th scope="col">{{ t('stock') }}</th><th scope="col">{{ t('vsMarket') }}</th></tr>
            </thead>
            <tbody>
              <tr class="pre">
                <th scope="row">{{ t('preRow') }}</th>
                <td :class="tone(item.mine.rawPre)">{{ pct(item.mine.rawPre) }}</td>
                <td :class="['strong', tone(gapOf(item.mine.rawPre, item.mine.dPre))]">{{ pctGap(item.mine.rawPre, item.mine.dPre) }}</td>
              </tr>
              <tr v-for="row in rows" :key="row.day">
                <th scope="row">{{ row.day }}{{ t('tradingDays') }}</th>
                <td :class="tone(row.raw)">{{ pct(row.raw) }}</td>
                <td :class="['strong', tone(gapOf(row.raw, row.gap))]">{{ pctGap(row.raw, row.gap) }}</td>
              </tr>
            </tbody>
          </table>
          <p v-if="preNote" class="note">{{ preNote }}</p>
          <p v-if="sameReport" class="note">{{ t('sameReport') }}</p>
          <p v-if="still" class="note warn">{{ t('stillPrice') }}</p>
        </template>
        <p v-else class="note">{{ t('noDate') }}</p>

        <template v-if="item.event">
          <h4 class="sub">{{ t('others') }}</h4>
          <PastReaction :name="item.eventName" :stats="item.stats" :mine="item.mine?.d20 ?? null" :t="t" />
        </template>
      </section>

      <section v-if="item.check" class="col">
        <h4>{{ t('checkWhere') }}</h4>
        <p class="where">
          <strong>{{ item.check.chapter }}</strong>
          <span v-if="item.check.section"> › {{ item.check.section }}</span>
        </p>
        <p class="note">{{ item.check.what }}</p>
        <ul v-if="quotes.length" class="quotes">
          <li v-for="quote in (openQuotes ? quotes : quotes.slice(0, 1))" :key="quote">“{{ quote }}”</li>
        </ul>
        <p v-else class="note">{{ t('noQuote') }}</p>
        <button v-if="quotes.length > 1" class="toggle" type="button" :aria-expanded="openQuotes" @click="openQuotes = !openQuotes">
          {{ openQuotes ? t('fewer') : t('more').replace('{n}', quotes.length - 1) }}
        </button>
        <a v-if="report" class="link" :href="report" target="_blank" rel="noopener">{{ t('openReport') }} ↗</a>
      </section>
    </div>
  </article>
</template>

<style scoped>
.card {
  padding: 20px 22px 22px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-top: 3px solid rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
}

.card.good { border-top-color: #4ade80; }
.card.caution { border-top-color: #fbbf24; }
.card.alert { border-top-color: #f87171; }

.head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.area {
  font-size: 18px;
  font-weight: 700;
}

.level {
  padding: 3px 10px;
  border: 1px solid currentColor;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.good .level { color: #4ade80; }
.neutral .level { color: rgba(255, 255, 255, 0.62); }
.caution .level { color: #fbbf24; }
.alert .level { color: #f87171; }

.body {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 22px;
  margin-top: 16px;
}

.col {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.col + .col {
  padding-left: 22px;
  border-left: 1px solid rgba(255, 255, 255, 0.1);
}

h4 {
  margin: 0;
  color: rgba(255, 255, 255, 0.55);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

h4.sub {
  margin-top: 10px;
}

p {
  margin: 0;
}

.line {
  font-size: 16px;
  font-weight: 700;
  line-height: 1.5;
}

.detail,
.note {
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
  line-height: 1.6;
}

.note.warn {
  color: #fbbf24;
}

.moves {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
  font-variant-numeric: tabular-nums;
}

.moves th,
.moves td {
  padding: 6px 4px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  text-align: right;
}

.moves th:first-child {
  text-align: left;
}

.moves thead th {
  color: rgba(255, 255, 255, 0.55);
  font-size: 12px;
  font-weight: 600;
}

.moves tbody th {
  font-weight: 500;
}

.moves .pre th,
.moves .pre td {
  border-bottom: 1px solid rgba(255, 255, 255, 0.25);
  color: rgba(255, 255, 255, 0.6);
}

.moves .strong {
  font-weight: 700;
}

.up { color: #f87171; }
.down { color: #60a5fa; }

.where {
  font-size: 14px;
  line-height: 1.5;
}

.where span {
  color: rgba(255, 255, 255, 0.7);
}

.quotes {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.quotes li {
  padding: 10px 12px;
  border-left: 3px solid #15803d;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.05);
  font-size: 14px;
  line-height: 1.6;
  overflow-wrap: anywhere;
}

.toggle {
  align-self: flex-start;
  padding: 0;
  border: 0;
  background: none;
  color: #4ade80;
  font: inherit;
  font-size: 13px;
  cursor: pointer;
}

.link {
  align-self: flex-start;
  color: #4ade80;
  font-size: 13px;
  font-weight: 700;
  text-decoration: none;
}

.toggle:hover,
.link:hover {
  text-decoration: underline;
}

.toggle:focus-visible,
.link:focus-visible {
  outline: 2px solid #4ade80;
  outline-offset: 2px;
}

@media (max-width: 1000px) {
  .body {
    grid-template-columns: 1fr;
  }

  .col + .col {
    padding-top: 18px;
    padding-left: 0;
    border-top: 1px solid rgba(255, 255, 255, 0.1);
    border-left: 0;
  }
}
</style>
