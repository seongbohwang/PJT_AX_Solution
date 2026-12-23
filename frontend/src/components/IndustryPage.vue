<script setup>
import { computed } from 'vue'
import { industries } from '../data/industries'
import { menuPages, menuSections } from '../menuPages'

const props = defineProps({
  industry: { type: Object, required: true },
  language: { type: String, required: true },
  labels: { type: Object, required: true },
})

const links = menuSections.find(section => section.id === 'industry').links
const content = computed(() => industries[props.industry.id])
const copy = computed(() => props.language === 'ko' ? {
  applications: 'AI 활용 분야',
  metric: '점검 지표',
  sources: '관련 뉴스와 자료',
  read: '원문 보기',
  newTab: '새 탭에서 열기',
} : {
  applications: 'AI applications',
  metric: 'Metrics',
  sources: 'News and research',
  read: 'Read source',
  newTab: 'Opens in a new tab',
})
</script>

<template>
  <main class="industry" :style="{ '--sector': industry.accent }">
    <header class="cover">
      <img :src="industry.image" :style="{ objectPosition: industry.coverPosition }" alt="" fetchpriority="high">
      <div class="wrap">
        <p class="eyebrow">{{ labels.menuIndustry }}</p>
        <h1>{{ labels[industry.id] }}</h1>
        <p class="lead">{{ labels[menuPages[industry.id].description] }}</p>
      </div>
    </header>

    <nav :aria-label="labels.menuIndustry">
      <div class="wrap">
        <RouterLink v-for="key in links" :key="key" :to="{ name: key }">
          {{ labels[key] }}
        </RouterLink>
      </div>
    </nav>

    <section class="wrap applications" aria-labelledby="application-title">
      <h2 id="application-title">{{ copy.applications }}</h2>
      <div class="columns">
        <article v-for="(item, index) in content.applications" :key="item.ko.title">
          <span class="number" aria-hidden="true">0{{ index + 1 }}</span>
          <h3>{{ item[language].title }}</h3>
          <p>{{ item[language].detail }}</p>
          <p class="metric"><strong>{{ copy.metric }}</strong>{{ item[language].metric }}</p>
        </article>
      </div>
    </section>

    <section class="sources" aria-labelledby="source-title">
      <div class="wrap">
        <h2 id="source-title">{{ copy.sources }}</h2>
        <a
          v-for="source in content.sources" :key="source.url"
          :href="source.url" target="_blank" rel="noopener noreferrer"
        >
          <div class="byline">
            <strong>{{ source[language].publisher }}</strong>
            <time :datetime="source.date">{{ source.date.replaceAll('-', '.') }}</time>
          </div>
          <div>
            <h3>{{ source[language].title }}</h3>
            <p>{{ source[language].summary }}</p>
          </div>
          <span class="external">
            {{ copy.read }}
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 16 16 4M4 4h12v12" /></svg>
            <span class="sr-only">{{ copy.newTab }}</span>
          </span>
        </a>
      </div>
    </section>
  </main>
</template>

<style scoped>
.industry {
  --ink: color-mix(in srgb, var(--sector) 55%, #0a1423);
  background: white;
  color: #111a26;
  letter-spacing: -0.025em;
  word-break: keep-all;
  overflow-wrap: anywhere;
}
.wrap { width: min(1160px, 88%); margin-inline: auto; }
h1, h2, h3, p { margin: 0; }
h2 { font-size: clamp(26px, 3vw, 34px); letter-spacing: -0.045em; }
h3 { font-size: 22px; line-height: 1.4; letter-spacing: -0.035em; }
p { color: #475569; line-height: 1.8; }
a { color: inherit; text-decoration: none; }

.cover {
  position: relative;
  isolation: isolate;
  background: #0a1624;
  padding: clamp(118px, 11vw, 164px) 0 clamp(56px, 6vw, 88px);
  color: white;
}
.cover img, .cover::after {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: -1;
  object-fit: cover;
}
.cover::after {
  content: "";
  background: linear-gradient(90deg, #06111ef2, #071420a8 47%, #0b162020 90%),
    linear-gradient(#040c18aa, transparent 45%, #0b132544);
}
.eyebrow {
  display: flex;
  align-items: center;
  gap: 12px;
  color: white;
  font-size: 15px;
  font-weight: 600;
}
.eyebrow::before { content: ""; width: 32px; height: 3px; background: var(--sector); }
h1 { margin: 10px 0 18px; font-size: clamp(44px, 5.6vw, 72px); line-height: 1.15; letter-spacing: -0.055em; }
.lead { max-width: 620px; color: #f4f7fb; font-size: clamp(17px, 1.5vw, 20px); text-wrap: balance; }

nav { border-bottom: 1px solid #dce1e7; }
nav .wrap { display: grid; grid-template-columns: repeat(4, 1fr); }
nav a {
  padding: 22px 4px;
  color: #5b6675;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
}
nav a:hover, nav a[aria-current] { color: #111a26; background: #f8f9fb; }
nav a[aria-current] { box-shadow: inset 0 -3px var(--sector); }

.applications, .sources { padding-block: clamp(44px, 5vw, 72px); }
.columns { display: grid; grid-template-columns: repeat(3, 1fr); margin-top: 36px; }
article { display: flex; flex-direction: column; padding-right: 2.6vw; }
article + article { border-left: 1px solid #dce1e7; padding-left: 2.6vw; }
article:last-child { padding-right: 0; }
.number { color: var(--ink); font: 600 15px/1.4 ui-monospace, monospace; letter-spacing: 0.03em; }
article h3 { margin: 12px 0; }
.metric { margin-top: auto; padding-top: 22px; color: #354354; font-size: 14px; text-wrap: pretty; }
.metric strong { color: var(--ink); margin-right: 10px; }

.sources { background: #f5f7fa; }
.sources h2 { border-bottom: 2px solid #182333; padding-bottom: 24px; }
.sources a {
  display: grid;
  grid-template-columns: 18% 1fr auto;
  align-items: center;
  gap: 3vw;
  padding-block: 30px;
  border-bottom: 1px solid #d7dfe8;
}
.byline { display: grid; gap: 8px; font-size: 15px; }
time { color: #586779; font-size: 14px; font-variant-numeric: tabular-nums; }
.sources h3 { margin-bottom: 8px; font-size: 20px; }
.sources p { font-size: 15px; }
.external { display: inline-flex; align-items: center; gap: 10px; font-size: 14px; font-weight: 600; }
svg { width: 16px; fill: none; stroke: currentColor; stroke-width: 1.7; }
.sources a:hover h3 { text-decoration: underline; text-underline-offset: 4px; }

@media (max-width: 920px) {
  .columns { grid-template-columns: 1fr; gap: 24px; margin-top: 24px; }
  article { padding: 0; }
  article + article { border: 0; border-top: 1px solid #dce1e7; padding: 24px 0 0; }
  .metric { padding-top: 12px; }
  .sources a { grid-template-columns: 1fr; gap: 16px; }
  .byline { display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }
}
@media (max-width: 680px) {
  .cover::after { background: linear-gradient(90deg, #06111ee6, #06111e99); }
  h1:lang(en) { font-size: clamp(30px, 9.4vw, 44px); }
  nav a { padding-block: 16px; font-size: 15px; }
  nav .wrap:lang(en) { grid-template-columns: repeat(2, 1fr); }
  nav a:lang(en) { font-size: 14px; padding-block: 12px; }
  h3, .sources h3 { font-size: 19px; }
}
</style>
