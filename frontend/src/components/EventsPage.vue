<script setup>
import { computed } from 'vue'
import { usePhotoGallery } from '../usePhotoGallery'

const props = defineProps({ language: { type: String, required: true } })
const copy = computed(() => props.language === 'ko' ? {
  title: '이벤트', previous: '이전 사진', next: '다음 사진', pause: '자동 넘김 일시정지', play: '자동 넘김 시작',
} : {
  title: 'Events', previous: 'Previous photo', next: 'Next photo', pause: 'Pause slideshow', play: 'Play slideshow',
})

const photos = [
  { id: 'neon', width: 1920, height: 2560, ko: '네온 조명 아래에서 찍은 두 사람의 거울 사진', en: 'Two people taking a mirror selfie under neon lights' },
  { id: 'night-sky', width: 1920, height: 1440, ko: '밤하늘 아래에서 브이 포즈를 한 두 사람', en: 'Two people making peace signs under the night sky' },
  { id: 'photo-booth', width: 1920, height: 2560, ko: '포토 부스 거울 앞에서 함께 찍은 사진', en: 'A mirror selfie at a photo booth' },
  { id: 'photo-strip', width: 1920, height: 2560, ko: '두 사람이 함께 찍은 포토그레이 네 컷 사진', en: 'Four Photogray portraits of two people' },
  { id: 'board-game-cafe', width: 1920, height: 1440, ko: '보드게임 카페에서 함께 보드게임을 하는 모습', en: 'Playing a board game together at a board game cafe' },
  { id: 'portrait', width: 413, height: 531, ko: '흰 배경에서 정장을 입고 찍은 증명사진', en: 'Formal portrait against a white background' },
]
const { gallery, active, paused, onScroll, moveGallery, togglePlayback } = usePhotoGallery(photos.length)
</script>

<template>
  <main class="events-page" @keydown.left.prevent="moveGallery(-1)" @keydown.right.prevent="moveGallery(1)">
    <div class="event-heading">
      <h1 id="events-title">{{ copy.title }}</h1>
      <div class="controls">
        <span class="count" :aria-live="paused ? 'polite' : 'off'">
          <b>{{ String(active + 1).padStart(2, '0') }}</b>
          <span class="progress" aria-hidden="true">
            <span :style="{ width: ((active + 1) / photos.length) * 100 + '%' }"></span>
          </span>
          <span class="sr-only">/</span>{{ String(photos.length).padStart(2, '0') }}
        </span>
        <button type="button" :aria-label="copy.previous" @click="moveGallery(-1)">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7" /></svg>
        </button>
        <button type="button" :aria-label="paused ? copy.play : copy.pause" @click="togglePlayback">
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path v-if="paused" fill="currentColor" d="M7 5 19 12 7 19Z" />
            <path v-else stroke-width="3.5" d="M8 5v14M16 5v14" />
          </svg>
        </button>
        <button type="button" :aria-label="copy.next" @click="moveGallery(1)">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7" /></svg>
        </button>
      </div>
    </div>
    <svg class="photo-filters" aria-hidden="true" width="0" height="0">
      <defs>
        <filter id="event-clarity" color-interpolation-filters="sRGB">
          <feGaussianBlur in="SourceGraphic" stdDeviation="0.8" edgeMode="duplicate" result="soft" />
          <feComposite in="SourceGraphic" in2="soft" operator="arithmetic" k2="1.22" k3="-0.22" />
        </filter>
      </defs>
    </svg>
    <section
      ref="gallery" class="event-photos" aria-labelledby="events-title"
      tabindex="0" @scroll="onScroll"
    >
      <template v-for="set in 3" :key="set">
        <img
          v-for="(photo, index) in photos" :key="photo.id"
          :class="{ active: active === index }"
          :src="'/images/events/' + photo.id + '.png'" :alt="set === 2 ? photo[language] : ''"
          :width="photo.width" :height="photo.height"
          :style="{ '--ratio': photo.width / photo.height, '--source-width': photo.width + 'px' }"
          draggable="false"
        >
      </template>
    </section>
  </main>
</template>

<style scoped>
.events-page {
  min-height: 100vh;
  padding: clamp(100px, 13svh, 132px) 0 48px;
  background: #fff;
  color: #10151b;
}

.event-heading, .controls, .count {
  display: flex;
  align-items: center;
}

.event-heading {
  justify-content: space-between;
  margin: 0 max(24px, (100% - 1200px) / 2) clamp(24px, 4svh, 44px);
}

h1 {
  margin: 0;
  font-size: clamp(28px, 4vw, 44px);
  letter-spacing: -0.05em;
  line-height: 1.2;
}

.count {
  gap: 12px;
  margin-right: 20px;
  color: #68707d;
  font: 15px Arial, sans-serif;
  font-variant-numeric: tabular-nums;
}

.count b { color: #10151b; }
.progress { width: clamp(44px, 8vw, 112px); height: 3px; background: #e5e7eb; }
.progress span { display: block; height: 100%; background: #eab308; transition: width 400ms; }

button {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: transparent;
  color: inherit;
}

button:hover { background: #f2f3f5; }
button svg { width: 22px; fill: none; stroke: currentColor; stroke-width: 2; }
.photo-filters { position: absolute; }

.event-photos {
  --height: min(94vw, clamp(280px, 58svh, 680px));
  position: relative;
  display: flex;
  align-items: center;
  gap: clamp(12px, 2vw, 32px);
  width: min(100%, 1440px, calc(var(--height) * 2.4));
  margin: auto;
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  scroll-behavior: smooth;
  scrollbar-width: none;
}

.event-photos img {
  flex: none;
  scroll-snap-align: center;
  width: min(80%, var(--source-width), calc(var(--height) * var(--ratio)));
  height: auto;
  opacity: 0.56;
  transition: opacity 450ms ease;
}

.event-photos img.active {
  opacity: 1;
  filter: url(#event-clarity);
}

@media (max-width: 600px) {
  .event-heading { margin-inline: 16px 6px; }
  .count { gap: 6px; margin-right: 4px; font-size: 13px; }
  .progress { width: 28px; }
}

@media (max-height: 550px) and (orientation: landscape) {
  .events-page { padding: 74px 0 12px; }
  .event-heading { margin-bottom: 10px; }
  .event-photos { --height: calc(90svh - 140px); }
}
</style>
