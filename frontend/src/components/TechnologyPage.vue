<script setup>
import { computed, nextTick, ref } from 'vue'
import { technologyStories } from '../data/technologyStories'

const props = defineProps({
  language: { type: String, required: true },
  labels: { type: Object, required: true },
})
const [feature, ...stories] = technologyStories
const selected = ref(null)
const reader = ref(null)
const copy = computed(() => props.language === 'ko' ? {
  read: '이야기 읽기',
  more: '더 많은 기술 이야기',
  source: '원문 보기',
  newTab: '새 탭에서 열기',
  close: '글 닫기',
} : {
  read: 'Read story',
  more: 'More stories',
  source: 'Read source',
  newTab: 'Opens in a new tab',
  close: 'Close story',
})

async function read(story) {
  selected.value = story
  await nextTick()
  reader.value.showModal()
  reader.value.scrollTop = 0
}
</script>

<template>
  <main class="technology">
    <header class="feature">
      <img :src="feature.image" alt="" fetchpriority="high">
      <div class="wrap">
        <div class="masthead">
          <span>{{ labels.menuInsights }}</span>
          <h1>{{ labels.technology }}</h1>
        </div>
        <p class="sr-only">{{ labels.technologyDescription }}</p>
        <h2>{{ feature[language].title }}</h2>
        <p class="lead">{{ feature[language].lead }}</p>
        <div class="actions">
          <button type="button" aria-haspopup="dialog" @click="read(feature)">
            {{ copy.read }} <span aria-hidden="true">→</span>
          </button>
          <div class="feature-meta">
            {{ feature.publisher }}
            <time :datetime="feature.date">{{ feature.date.replaceAll('-', '.') }}</time>
          </div>
        </div>
      </div>
      <a class="photo" :href="feature.photoUrl" target="_blank" rel="noopener noreferrer">
        {{ feature.credit }} <span class="sr-only">{{ copy.newTab }}</span>
      </a>
    </header>

    <section class="wrap collection" aria-labelledby="more-stories">
      <h2 id="more-stories">{{ copy.more }}</h2>
      <div class="stories">
        <article v-for="story in stories" :key="story.url">
          <div class="thumbnail">
            <img :src="story.image" :alt="story[language].caption" loading="lazy">
          </div>
          <div class="byline">
            <strong>{{ story[language].topic }}</strong>
            <span>{{ story.publisher }}</span>
            <time :datetime="story.date">{{ story.date.replaceAll('-', '.') }}</time>
          </div>
          <h3>
            <button type="button" aria-haspopup="dialog" @click="read(story)">
              {{ story[language].title }}
              <span aria-hidden="true">→</span>
            </button>
          </h3>
          <p>{{ story[language].lead }}</p>
        </article>
      </div>
    </section>

    <dialog ref="reader" class="reader" aria-labelledby="story-title" @close="selected = null">
      <template v-if="selected">
        <header>
          <strong>{{ selected[language].topic }}</strong>
          <button type="button" :aria-label="copy.close" autofocus @click="reader.close()">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 5 14 14M19 5 5 19" /></svg>
          </button>
        </header>
        <article>
          <h2 id="story-title">{{ selected[language].title }}</h2>
          <div class="byline">
            {{ selected.publisher }}
            <time :datetime="selected.date">{{ selected.date.replaceAll('-', '.') }}</time>
          </div>
          <figure>
            <img :src="selected.image" :alt="selected[language].caption">
            <figcaption v-if="selected.credit">
              {{ selected[language].caption }} ·
              <a :href="selected.photoUrl" target="_blank" rel="noopener noreferrer">
                {{ selected.credit }} <span class="sr-only">{{ copy.newTab }}</span>
              </a>
            </figcaption>
          </figure>
          <p v-for="paragraph in selected[language].paragraphs" :key="paragraph">{{ paragraph }}</p>
          <a class="source" :href="selected.url" target="_blank" rel="noopener noreferrer">
            {{ copy.source }} · {{ selected.publisher }} <span aria-hidden="true">↗</span>
            <span class="sr-only">{{ copy.newTab }}</span>
          </a>
        </article>
      </template>
    </dialog>
  </main>
</template>

<style scoped>
.technology, .reader {
  color: #101b2b;
  background: #fff;
  letter-spacing: -0.025em;
  word-break: keep-all;
  overflow-wrap: anywhere;
}
.wrap { width: min(1160px, 88%); margin: auto; }
h1, h2, h3, p, figure { margin: 0; }
h2, h3 { letter-spacing: -0.045em; text-wrap: balance; }
p { color: #4a586a; line-height: 1.8; }
button { border: 0; background: none; padding: 0; color: inherit; letter-spacing: inherit; }
a { color: inherit; text-underline-offset: 3px; }
img { display: block; width: 100%; height: 100%; object-fit: cover; }

.feature {
  position: relative;
  isolation: isolate;
  padding: clamp(116px, 10vw, 152px) 0 clamp(68px, 6vw, 96px);
  background: #040b13;
  color: white;
}
.feature img, .feature::after { position: absolute; inset: 0; z-index: -1; }
.feature img { width: 82%; left: auto; object-position: center 51%; }
.feature::after {
  content: "";
  background: linear-gradient(90deg, #040b13 18%, #040e1ec9 39%, transparent 75%),
    linear-gradient(#040b134d, transparent 70%, #040b13aa);
}
.masthead, .actions, .byline { display: flex; align-items: center; flex-wrap: wrap; gap: 12px; }
.masthead { color: #d7e2ef; font-size: 16px; }
.masthead span { border-right: 1px solid #ffffff66; padding-right: 12px; }
h1 { color: white; font-size: 18px; }
.feature h2 {
  max-width: 12em;
  font-size: clamp(36px, 4.2vw, 56px);
  line-height: 1.27;
  margin-block: 26px 18px;
}
.feature h2:lang(en) { max-width: 11em; }
.lead { max-width: 535px; font-size: 17px; color: #eef3fa; text-wrap: balance; }
.actions { margin-top: 30px; font-size: 14px; color: #e0e7ee; }
.feature-meta { display: flex; gap: 12px; }
.actions button {
  display: inline-flex;
  align-items: center;
  gap: 22px;
  padding: 0 18px;
  min-height: 48px;
  background: white;
  color: #111b27;
  font-weight: 700;
  margin-right: 10px;
}
.actions button:hover { background: #dfeafa; }
button span { font-size: 21px; font-weight: 400; }
.photo { position: absolute; right: 22px; bottom: 14px; font-size: 12px; text-decoration: none; }
.photo:hover { text-decoration: underline; }

.collection { padding-block: clamp(42px, 4vw, 64px) 88px; }
.collection h2 { font-size: clamp(26px, 3vw, 34px); margin-bottom: 28px; }
.stories { display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px; }
.stories article { position: relative; }
.thumbnail { overflow: hidden; aspect-ratio: 1.8; background: #edf1f6; }
.byline { font-size: 14px; color: #556477; gap: 10px; }
.stories .byline { margin: 20px 0 12px; }
strong, .source { color: #1d529b; }
h3 { font-size: clamp(20px, 1.8vw, 24px); line-height: 1.45; margin-bottom: 12px; }
h3 button { display: flex; gap: 12px; justify-content: space-between; width: 100%; text-align: left; }
h3 button::after { content: ""; position: absolute; inset: 0; }
h3 button:focus-visible { outline: none; }
h3 button:focus-visible::after { outline: 2px solid #195bb8; outline-offset: 5px; }
.stories article:hover h3 { color: #1d529b; }
@media (prefers-reduced-motion: no-preference) {
  .thumbnail img { transition: transform 250ms ease; }
  .stories article:hover img { transform: scale(1.04); }
}

:global(body:has(dialog.reader[open])) { overflow: hidden; }
.reader {
  --gutter: clamp(20px, 5vw, 56px);
  width: min(760px, 94vw);
  max-height: 90dvh;
  padding: 0;
  border: 0;
  overscroll-behavior: contain;
}
.reader::backdrop { background: #030b16bb; }
.reader header {
  display: flex;
  position: sticky;
  top: 0;
  background: white;
  align-items: center;
  justify-content: space-between;
  padding: 8px var(--gutter);
  border-bottom: 1px solid #e5e9ee;
}
.reader button { width: 44px; height: 44px; margin-right: -10px; }
.reader svg { width: 24px; stroke: currentColor; stroke-width: 1.7; }
.reader article { padding: 32px var(--gutter) 48px; }
.reader h2 { margin-bottom: 12px; font-size: clamp(25px, 4vw, 36px); line-height: 1.35; }
figure { margin-block: 24px; }
figure img { aspect-ratio: 2.2; height: auto; }
figcaption { font-size: 12px; line-height: 1.6; color: #556477; margin-top: 8px; }
.reader p { font-size: 17px; color: #253448; margin-top: 18px; }
.source { display: inline-block; margin-top: 32px; font-weight: 700; }

@media (max-width: 900px) {
  .feature::after { background: linear-gradient(90deg, #040b13 18%, #040b1399 100%); }
  .stories { grid-template-columns: 1fr; gap: 36px; }
  .stories .byline { margin-top: 0; }
}
@media (641px <= width <= 900px) {
  .stories article {
    display: grid;
    grid-template-columns: 36% 1fr;
    column-gap: 24px;
    align-content: start;
    grid-template-rows: auto auto 1fr;
  }
  .thumbnail { grid-row: 1 / 4; aspect-ratio: 1.4; }
}
@media (max-width: 640px) {
  .feature { padding: 100px 0 56px; }
  .feature img { width: 100%; }
  .feature::after { background: linear-gradient(100deg, #061120dc, #06112070), linear-gradient(transparent, #040b1399); }
  .feature h2 { font-size: clamp(29px, 8vw, 36px); }
  .lead, .reader p { font-size: 16px; }
  .actions { font-size: 13px; gap: 8px; }
  .actions button { margin-right: 0; padding-inline: 12px; gap: 12px; }
  .thumbnail { margin-bottom: 18px; }
}
@media (max-width: 420px) {
  .actions { gap: 16px; }
  .feature-meta { flex-direction: column; gap: 4px; }
}
</style>
