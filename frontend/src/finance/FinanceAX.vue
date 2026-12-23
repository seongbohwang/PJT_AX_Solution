<script setup>
// 금융 AX 페이지: 회사를 검색하면 주요 항목, 먼저 확인할 신호, 과거 주가 반응을 보여 준다.
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { text } from './text'
import samples from './sample.json'
import SolutionMenu from '../components/SolutionMenu.vue'
import ItemCard from './ItemCard.vue'
import BarChart from './BarChart.vue'
import LineChart from './LineChart.vue'
import AnalysisPanel from './AnalysisPanel.vue'
import Liquidity from './panels/Liquidity.vue'
import Profitability from './panels/Profitability.vue'
import Leverage from './panels/Leverage.vue'
import Efficiency from './panels/Efficiency.vue'
import CashFlow from './panels/CashFlow.vue'
import StockTrend from './panels/StockTrend.vue'
import { analyses, insightPayload, sampleInsight, years as analysisYears } from './metrics'

const props = defineProps({
  language: { type: String, default: 'ko' },
  solutionLinks: { type: Array, required: true },
  menuLabels: { type: Object, required: true },
})
const emit = defineEmits(['home'])

const query = ref('')
const suggestions = ref([])
const loading = ref(false)
const step = ref(0)
const error = ref('')
const data = ref(null)
const openProofs = ref(false)
const examples = ['삼성전자', '카카오', '제이스코홀딩스']
// 재무 분석 패널: 켜고 끄거나 그 패널로 바로 간다(생산 AX의 분석 바로가기와 같은 방식).
const panelBodies = { liquidity: Liquidity, profitability: Profitability, leverage: Leverage, efficiency: Efficiency, cashflow: CashFlow, stock: StockTrend }
// 주가 추세는 LLM에 보내지 않으므로 analyses(LLM 지표) 밖에 따로 둔다.
const panels = [...analyses, { key: 'stock' }]
// 켜져 있는 패널을 켠 순서대로 담는다. 새로 켠 패널은 맨 아래에 붙는다.
const openPanels = ref(panels.map((item) => item.key))
const isOpen = (key) => openPanels.value.includes(key)
const openList = computed(() => openPanels.value.map((key) => panels.find((item) => item.key === key)))
function togglePanel(key) {
  openPanels.value = isOpen(key) ? openPanels.value.filter((k) => k !== key) : [...openPanels.value, key]
}
// 검색한 회사가 있으면 그 회사의 실제 주가로 추세를 본다.
const stockLabel = computed(() => (data.value?.prices?.close?.length > 130
  ? t('realPrices').replace('{name}', data.value.company.name).replace('{date}', data.value.asOf)
  : t('virtualPrices')))
async function jumpTo(key) {
  if (!isOpen(key)) openPanels.value = [...openPanels.value, key]
  await nextTick()
  const panel = document.getElementById(`fx-${key}`)
  panel?.focus({ preventScroll: true })
  panel?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
}

// LLM 해설: 동의한 경우에만 지표 숫자를 보낸다. 실패하면 예시 해설을 보여 준다.
const consent = ref(false)
const insight = ref(null)
const insightLoading = ref(false)
const insightError = ref('')
const insightFor = (key) => insight.value?.analyses.find((item) => item.key === key) ?? null
function cookie(name) {
  const hit = document.cookie.split('; ').find((item) => item.startsWith(`${name}=`))
  return hit ? decodeURIComponent(hit.split('=')[1]) : ''
}
async function explain() {
  if (insightLoading.value) return
  insightError.value = ''
  if (!consent.value) {
    insightError.value = t('consentRequired')
    return
  }
  insightLoading.value = true
  insight.value = null
  try {
    await fetch('/api/csrf/', { cache: 'no-store' })
    const response = await fetch('/api/finance/insight/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': cookie('csrftoken') },
      body: JSON.stringify({ ...insightPayload, consent: true, language: props.language }),
    })
    const body = await response.json().catch(() => ({}))
    if (!response.ok) throw new Error(body.error || t('error'))
    insight.value = body
  } catch (e) {
    insightError.value = e instanceof Error && e.message ? e.message : t('error')
    insight.value = { ...sampleInsight[props.language === 'en' ? 'en' : 'ko'], sample: true }
  } finally {
    insightLoading.value = false
  }
}
let searchTimer
let stepTimer

const t = (key) => text[props.language][key] ?? text.ko[key]

// 분석 결과의 **굵은 글씨**만 살리고 나머지는 글자 그대로 보이게 한다.
function bold(value) {
  const safe = String(value ?? '')
    .replace(/\\(.)/g, '$1')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  return safe.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
}

watch(query, (value) => {
  window.clearTimeout(searchTimer)
  if (!value.trim() || loading.value) {
    suggestions.value = []
    return
  }
  searchTimer = window.setTimeout(async () => {
    try {
      const response = await fetch(`/api/finance/search/?q=${encodeURIComponent(value.trim())}`)
      const body = await response.json()
      suggestions.value = response.ok ? body.results : []
    } catch {
      suggestions.value = []
    }
  }, 250)
})

async function analyze(name = query.value) {
  const target = name.trim()
  if (!target || loading.value) return
  query.value = target
  suggestions.value = []
  loading.value = true
  error.value = ''
  data.value = null
  openProofs.value = false
  step.value = 0
  stepTimer = window.setInterval(() => {
    step.value = Math.min(step.value + 1, t('steps').length - 1)
  }, 4000)
  try {
    const response = await fetch(`/api/finance/report/?q=${encodeURIComponent(target)}`)
    const body = await response.json().catch(() => ({}))
    if (!response.ok) throw new Error(body.error || t('error'))
    data.value = body
  } catch (e) {
    error.value = e instanceof Error && e.message ? e.message : t('error')
    data.value = { ...(samples[target] ?? samples['삼성전자']), sample: true }
  } finally {
    window.clearInterval(stepTimer)
    loading.value = false
  }
}

onBeforeUnmount(() => {
  window.clearTimeout(searchTimer)
  window.clearInterval(stepTimer)
})

const signalCount = computed(() => data.value?.signals.length ?? 0)
const moreGuide = computed(() => {
  const used = new Set((data.value?.items ?? []).map((item) => item.check?.chapter + item.check?.section))
  return (data.value?.guide ?? []).filter((part) => part.quotes.length && !used.has(part.chapter + part.section))
})
</script>

<template>
  <div class="fx">
    <nav class="production-overview-breadcrumb" :aria-label="t('section')">
      <a href="/" @click.prevent="emit('home')">{{ t('home') }}</a>
      <span aria-hidden="true">/</span>
      <SolutionMenu :links="solutionLinks" :labels="menuLabels" />
    </nav>
    <header class="production-overview-hero">
      <p class="production-overview-kicker">{{ t('section') }}</p>
      <h1 class="production-overview-title">{{ t('title') }}</h1>
      <p class="production-overview-description">{{ t('lead') }}</p>
    </header>

    <form class="fx-search" role="search" @submit.prevent="analyze()">
      <label class="sr-only" for="fx-query">{{ t('placeholder') }}</label>
      <div class="fx-search-box">
        <input
          id="fx-query"
          v-model="query"
          type="text"
          autocomplete="off"
          :placeholder="t('placeholder')"
          :disabled="loading"
          @keydown.esc="suggestions = []"
        />
        <ul v-if="suggestions.length" class="fx-suggestions" role="listbox">
          <li v-for="item in suggestions" :key="item.code">
            <button type="button" @click="analyze(item.name)">
              <strong>{{ item.name }}</strong>
              <span>{{ item.code }} · {{ item.market }} · {{ item.industry }}</span>
            </button>
          </li>
        </ul>
      </div>
      <button class="hero-link primary-link" type="submit" :disabled="loading">
        {{ t('search') }}
        <span aria-hidden="true">↗</span>
      </button>
    </form>
    <p class="fx-examples">
      <span>{{ t('examples') }}</span>
      <button v-for="name in examples" :key="name" type="button" :disabled="loading" @click="analyze(name)">
        {{ name }}
      </button>
    </p>
    <div class="fx-areas">
      <span>{{ t('areasTitle') }}</span>
      <div v-for="item in panels" :key="item.key" :class="['panel-shortcut', { enabled: isOpen(item.key) }]">
        <button type="button" class="panel-switch" role="switch" :aria-checked="isOpen(item.key)"
          :aria-controls="`fx-${item.key}`" @click="togglePanel(item.key)">
          <span aria-hidden="true"></span>{{ t('analysisNames')[item.key] }}
        </button>
        <button type="button" class="panel-jump" :aria-controls="`fx-${item.key}`"
          :aria-label="`${t('jump')} · ${t('analysisNames')[item.key]}`" :title="t('jump')" @click="jumpTo(item.key)">
          <svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">
            <path d="M8 2v11m-5-5 5 5 5-5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" />
          </svg>
        </button>
      </div>
    </div>
    <div class="fx-footer">
      <label class="fx-consent">
        <input v-model="consent" type="checkbox">
        <span>{{ t('consentLabel') }}</span>
      </label>
      <details class="fx-privacy">
        <summary>{{ t('privacyTitle') }}</summary>
        <p v-for="line in t('privacyLines')" :key="line">{{ line }}</p>
      </details>
    </div>

    <section v-if="loading" class="fx-card fx-loading" aria-live="polite">
      <p>{{ t('loading') }}</p>
      <ol>
        <li v-for="(name, index) in t('steps')" :key="name" :class="{ done: index < step, now: index === step }">
          {{ name }}
        </li>
      </ol>
    </section>

    <p v-if="error" class="fx-card fx-error" role="alert">{{ error }}<template v-if="data?.sample">{{ ' ' + t('sampleNote').replace('{name}', data.company.name).replace('{date}', data.asOf) }}</template></p>

    <div v-if="data" class="fx-result">
      <header class="fx-company">
        <div>
          <h2>{{ data.company.name }}</h2>
          <p>{{ data.company.code }} · {{ data.company.market }} · {{ data.company.industry }}</p>
        </div>
        <a v-if="data.report" class="fx-link" :href="data.report" target="_blank" rel="noopener">
          {{ t('report') }} ↗
        </a>
      </header>
      <p v-if="data.company.about" class="fx-about"><span>{{ t('about') }}</span>{{ data.company.about }}</p>

      <section class="fx-section" aria-labelledby="fx-signals">
        <h3 id="fx-signals">{{ t('signals') }} <small v-if="signalCount">{{ signalCount }}</small></h3>
        <p v-if="!signalCount" class="fx-muted">{{ t('noSignals') }}</p>
        <ul v-else class="fx-signals">
          <li v-for="signal in data.signals" :key="signal.theme">
            <strong>{{ signal.theme }}</strong>
            <span>
              <span v-html="bold(signal.texts.slice(0, 3).join(' · '))"></span>
              <small v-if="signal.why" class="fx-why">{{ signal.why }}</small>
            </span>
          </li>
        </ul>
        <button v-if="signalCount" class="fx-toggle" type="button" :aria-expanded="openProofs" @click="openProofs = !openProofs">
          {{ t('proofs') }} <span aria-hidden="true">{{ openProofs ? '−' : '+' }}</span>
        </button>
        <div v-if="openProofs" class="fx-proofs">
          <div v-for="signal in data.signals" :key="signal.theme">
            <strong>{{ signal.theme }}</strong>
            <ul>
              <li v-for="proof in signal.proofs" :key="proof.text">
                <span v-html="bold(proof.text)"></span>
                <a v-if="proof.url" :href="proof.url" target="_blank" rel="noopener">{{ t('source') }} ↗</a>
              </li>
            </ul>
          </div>
        </div>
      </section>

      <section class="fx-section" aria-labelledby="fx-items">
        <h3 id="fx-items">{{ t('items') }}</h3>
        <p class="fx-muted">{{ t('itemsLead') }}</p>
        <div class="fx-items">
          <ItemCard v-for="item in data.items" :key="item.area + item.line" :item="item" :report="data.report" :t="t" />
        </div>
      </section>

      <section v-if="moreGuide.length" class="fx-section" aria-labelledby="fx-guide">
        <h3 id="fx-guide">{{ t('guide') }}</h3>
        <p class="fx-muted">{{ t('guideLead') }}</p>
        <div class="fx-guide">
          <article v-for="part in moreGuide" :key="part.key">
            <p class="fx-where"><strong>{{ part.chapter }}</strong><span v-if="part.section"> › {{ part.section }}</span></p>
            <p class="fx-muted">{{ part.what }}</p>
            <blockquote v-if="part.quotes.length">“{{ part.quotes[0] }}”</blockquote>
          </article>
        </div>
        <a v-if="data.report" class="fx-link" :href="data.report" target="_blank" rel="noopener">{{ t('openReport') }} ↗</a>
      </section>

      <div class="fx-grid">
        <section class="fx-section" aria-labelledby="fx-results">
          <h3 id="fx-results">{{ t('results') }}</h3>
          <BarChart :results="data.results" />
        </section>
        <section class="fx-section" aria-labelledby="fx-price">
          <h3 id="fx-price">{{ t('price') }}</h3>
          <LineChart :dates="data.prices.dates" :values="data.prices.close" />
        </section>
      </div>

      <div class="fx-grid">
        <section class="fx-section" aria-labelledby="fx-basics">
          <h3 id="fx-basics">{{ t('basics') }}</h3>
          <dl class="fx-basics">
            <template v-for="row in data.basics" :key="row.label">
              <dt>{{ row.label }}</dt>
              <dd v-html="bold(row.value)"></dd>
            </template>
          </dl>
        </section>
        <section class="fx-section" aria-labelledby="fx-questions">
          <h3 id="fx-questions">{{ t('questions') }}</h3>
          <ol class="fx-questions">
            <li v-for="item in data.questions" :key="item">{{ item }}</li>
          </ol>
        </section>
      </div>

      <p v-if="data.missing.length" class="fx-card fx-error">{{ t('missing') }}: {{ data.missing.join(', ') }}</p>
      <p class="fx-disclaimer">{{ t('disclaimer') }} ({{ data.asOf }})</p>
    </div>

    <section class="fx-section fx-analysis" aria-labelledby="fx-analysis-title">
      <div class="fx-analysis-head">
        <div>
          <h3 id="fx-analysis-title">{{ t('analysisTitle') }}</h3>
          <p class="fx-muted">{{ t('analysisLead') }}</p>
        </div>
        <button class="hero-link primary-link" type="button" :disabled="insightLoading" @click="explain">
          {{ insightLoading ? t('insightLoading') : t('insightButton') }}
          <span v-if="!insightLoading" aria-hidden="true">↗</span>
        </button>
      </div>
      <p v-if="insightError" class="fx-card fx-error" role="alert">
        {{ insightError }}<template v-if="insight?.sample">{{ ' ' + t('insightSample') }}</template>
      </p>
      <div v-if="insight" class="fx-card fx-insight" aria-live="polite">
        <p class="fx-insight-title">{{ insight.sample ? t('insightSampleTitle') : t('insightTitle') }}</p>
        <p>{{ insight.summary }}</p>
        <template v-if="insight.checks.length">
          <p class="fx-insight-title">{{ t('insightChecks') }}</p>
          <ul><li v-for="item in insight.checks" :key="item">{{ item }}</li></ul>
        </template>
      </div>
      <template v-for="item in openList" :key="item.key">
        <AnalysisPanel :analysis="item" :years="analysisYears" :t="t" :insight="insightFor(item.key)"
          :label="item.key === 'stock' ? stockLabel : ''">
          <component :is="panelBodies[item.key]" :language="language" v-bind="item.key === 'stock' ? { prices: data?.prices } : {}" />
        </AnalysisPanel>
      </template>
    </section>
  </div>
</template>

<style scoped>
.fx {
  --accent: #15803d;
  --accent-hover: #166534;
  --accent-foreground: #fff;
  --good: #4ade80;
  --caution: #fbbf24;
  --alert: #f87171;
  --line: rgba(255, 255, 255, 0.12);
  --muted: rgba(255, 255, 255, 0.62);
  position: relative;
  z-index: 1;
  width: min(750px, 100%);
  margin: 0 auto;
}

.fx-search {
  display: flex;
  gap: 12px;
  margin-top: 36px;
}

.fx-search-box {
  position: relative;
  flex: 1;
}

.fx-search input {
  width: 100%;
  min-height: 46px;
  padding: 0 16px;
  border: 1px solid rgba(255, 255, 255, 0.55);
  border-radius: 2px;
  background: rgba(13, 19, 25, 0.4);
  color: #fff;
  font: inherit;
  font-size: 15px;
  outline-color: var(--accent);
}

.fx-search input::placeholder {
  color: rgba(255, 255, 255, 0.5);
}

.fx-search .hero-link:disabled,
.fx-examples button:disabled {
  opacity: 0.6;
  cursor: wait;
}

.fx-suggestions {
  position: absolute;
  z-index: 3;
  top: calc(100% + 6px);
  right: 0;
  left: 0;
  margin: 0;
  padding: 6px;
  list-style: none;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 16px 50px rgba(0, 0, 0, 0.3);
}

.fx-suggestions button {
  display: flex;
  width: 100%;
  flex-direction: column;
  gap: 2px;
  padding: 10px 12px;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: #101318;
  text-align: left;
}

.fx-suggestions button:hover,
.fx-suggestions button:focus-visible {
  background: #f1f5f2;
}

.fx-suggestions span {
  color: #5b6470;
  font-size: 13px;
}

.fx-examples {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin: 14px 0 0;
  color: var(--muted);
  font-size: 13px;
}

.fx-examples button {
  padding: 6px 12px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: transparent;
  color: #fff;
  font-size: 13px;
}

.fx-examples button:hover {
  border-color: var(--accent);
}

/* 분석 분야: 생산 AX의 분석 바로가기와 같은 모양 */
.fx-areas {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px 5px;
  margin: 12px 0 0;
  color: var(--muted);
  font-size: 12px;
}
.fx-areas > span { margin-right: 2px; }
.panel-shortcut {
  display: inline-flex;
  align-items: center;
  border: 1px solid #373b41;
  border-radius: 999px;
  color: #b3bbc6;
  background: #101214;
}
.panel-shortcut.enabled {
  border-color: #226744;
  background: #0a2117;
  color: #a1f2c1;
}
.panel-shortcut button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 32px;
  border: 0;
  border-radius: 999px;
  background: transparent;
  color: inherit;
  font: inherit;
  font-weight: 600;
}
.panel-switch { gap: 5px; padding: 0 4px 0 7px; }
.panel-switch span {
  width: 24px;
  height: 14px;
  border-radius: 9px;
  background: #515762;
  padding: 2px;
}
.panel-switch span::after {
  content: '';
  display: block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #e1e7ef;
}
.enabled .panel-switch span { background: #46de8a; }
.enabled .panel-switch span::after { transform: translateX(10px); background: #092417; }
.panel-shortcut .panel-jump { width: 25px; padding: 0 2px 0 0; }
.panel-jump::before {
  content: '';
  height: 13px;
  border-left: 1px solid currentColor;
  opacity: .35;
  margin-right: 5px;
}
.panel-shortcut button:is(:hover, :focus-visible) {
  color: #fff;
  background: #ffffff12;
}

.fx-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px 14px;
  margin: 12px 0 0;
}
.fx-consent {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  color: rgba(255, 255, 255, 0.74);
  font-size: 12px;
  line-height: 1.6;
}
.fx-consent input { flex: none; margin: 4px 0 0; accent-color: #22c55e; }
.fx-analysis { display: grid; gap: 14px; }
.fx-analysis-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 12px; }
.fx-analysis-head h3 { margin: 0; }
.fx-insight { display: grid; gap: 6px; color: rgba(255, 255, 255, 0.86); font-size: 14px; line-height: 1.7; }
.fx-insight p, .fx-insight ul { margin: 0; }
.fx-insight ul { padding-left: 18px; }
.fx-insight-title { color: var(--good); font-size: 12px; font-weight: 700; }
.fx-privacy {
  color: rgba(255, 255, 255, 0.74);
  font-size: 12px;
  line-height: 1.6;
}
.fx-privacy summary {
  width: fit-content;
  color: #4ade80;
  cursor: pointer;
  font-weight: 600;
}
.fx-privacy p { margin: 8px 0 0; }

.fx-card {
  margin: 28px 0 0;
  padding: 20px 22px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
}

.fx-loading p {
  margin: 0 0 12px;
}

.fx-loading ol {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
  margin: 0;
  padding: 0;
  list-style: none;
  color: var(--muted);
  font-size: 14px;
}

.fx-loading li::before {
  content: '○ ';
}

.fx-loading li.done {
  color: #fff;
}

.fx-loading li.done::before {
  content: '✓ ';
  color: var(--good);
}

.fx-loading li.now {
  color: #fff;
  font-weight: 700;
}

.fx-loading li.now::before {
  content: '● ';
  color: var(--accent);
}

.fx-error {
  border-color: rgba(248, 113, 113, 0.5);
  color: #fecaca;
}

.fx-result {
  margin-top: 56px;
}

.fx-company {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--line);
}

.fx-company h2 {
  margin: 0;
  font-size: clamp(28px, 4vw, 40px);
  letter-spacing: -0.03em;
}

.fx-company p {
  margin: 6px 0 0;
  color: var(--muted);
}

.fx-link {
  color: var(--good);
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
}

.fx-link:hover {
  text-decoration: underline;
}

.fx-about {
  margin: 20px 0 0;
  color: rgba(255, 255, 255, 0.86);
  line-height: 1.8;
}

.fx-about span {
  display: block;
  margin-bottom: 4px;
  color: var(--accent);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.fx-section {
  margin-top: 44px;
}

.fx-section h3 {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 6px;
  font-size: 22px;
  letter-spacing: -0.02em;
}

.fx-section h3 small {
  display: inline-grid;
  min-width: 26px;
  height: 26px;
  padding: 0 8px;
  place-items: center;
  border-radius: 999px;
  background: var(--accent);
  font-size: 13px;
}

.fx-muted {
  margin: 0 0 16px;
  color: var(--muted);
  font-size: 14px;
  line-height: 1.6;
}

.fx-signals {
  display: grid;
  gap: 10px;
  margin: 14px 0 0;
  padding: 0;
  list-style: none;
}

.fx-signals li {
  display: grid;
  grid-template-columns: minmax(150px, 220px) 1fr;
  gap: 16px;
  padding: 14px 18px;
  border: 1px solid rgba(251, 191, 36, 0.35);
  border-left: 4px solid var(--caution);
  border-radius: 12px;
  background: rgba(251, 191, 36, 0.06);
  line-height: 1.6;
}

.fx-signals strong::before {
  content: '⚠ ';
  color: var(--caution);
}

.fx-toggle {
  margin-top: 12px;
  padding: 8px 0;
  border: 0;
  background: transparent;
  color: var(--good);
  font-size: 14px;
  font-weight: 600;
}

.fx-proofs {
  display: grid;
  gap: 16px;
  margin-top: 6px;
  padding: 18px 20px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.03);
  font-size: 14px;
  line-height: 1.7;
}

.fx-proofs ul {
  margin: 6px 0 0;
  padding-left: 18px;
}

.fx-proofs a {
  margin-left: 8px;
  color: var(--good);
}

.fx-items {
  display: grid;
  gap: 16px;
}

.fx-why {
  display: block;
  margin-top: 4px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.6;
}

.fx-guide {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 14px;
  margin-bottom: 14px;
}

.fx-guide article {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
}

.fx-guide p {
  margin: 0;
}

.fx-where {
  font-size: 14px;
  line-height: 1.5;
}

.fx-guide blockquote {
  margin: 0;
  padding: 10px 12px;
  border-left: 3px solid var(--accent);
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.05);
  font-size: 14px;
  line-height: 1.6;
}

.fx-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 0 32px;
}

.fx-basics {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 10px 18px;
  margin: 14px 0 0;
}

.fx-basics dt {
  color: var(--muted);
}

.fx-basics dd {
  margin: 0;
}

.fx-questions {
  margin: 14px 0 0;
  padding-left: 20px;
  line-height: 1.9;
}

.fx-disclaimer {
  margin: 44px 0 0;
  color: rgba(255, 255, 255, 0.5);
  font-size: 13px;
  line-height: 1.7;
}

@media (max-width: 600px) {
  .fx-search {
    flex-direction: column;
  }

  .fx-signals li {
    grid-template-columns: 1fr;
    gap: 4px;
  }
}
</style>
