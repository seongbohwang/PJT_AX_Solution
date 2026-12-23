<script setup>
// 금융 AX 페이지: 회사를 검색하면 주요 항목, 먼저 확인할 신호, 과거 주가 반응을 보여 준다.
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { text } from './text'
import ItemCard from './ItemCard.vue'
import BarChart from './BarChart.vue'
import LineChart from './LineChart.vue'

const props = defineProps({ language: { type: String, default: 'ko' } })
const emit = defineEmits(['home', 'menu', 'chat'])

const query = ref('')
const suggestions = ref([])
const loading = ref(false)
const step = ref(0)
const error = ref('')
const data = ref(null)
const openProofs = ref(false)
const examples = ['삼성전자', '카카오', '제이스코홀딩스']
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
    <nav class="page-breadcrumb" :aria-label="t('section')">
      <a href="/" @click.prevent="emit('home')">{{ t('home') }}</a>
      <span aria-hidden="true">/</span>
      <span>{{ t('section') }}</span>
    </nav>
    <p class="page-category">{{ t('section') }}</p>
    <h1 class="page-title">{{ t('title') }}</h1>
    <p class="page-description">{{ t('lead') }}</p>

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

    <section v-if="loading" class="fx-card fx-loading" aria-live="polite">
      <p>{{ t('loading') }}</p>
      <ol>
        <li v-for="(name, index) in t('steps')" :key="name" :class="{ done: index < step, now: index === step }">
          {{ name }}
        </li>
      </ol>
    </section>

    <p v-if="error" class="fx-card fx-error" role="alert">{{ error }}</p>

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

    <div class="page-actions">
      <button class="hero-link" type="button" @click="emit('chat')">
        {{ t('askAi') }}
        <span aria-hidden="true">＋</span>
      </button>
      <button class="hero-link" type="button" @click="emit('menu')">
        {{ t('siteMenu') }}
        <span aria-hidden="true">＋</span>
      </button>
    </div>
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
  width: min(1100px, 100%);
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
