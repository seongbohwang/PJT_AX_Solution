<script setup>
import { computed } from 'vue'
import { usePhotoGallery } from '../usePhotoGallery'

const props = defineProps({ language: { type: String, required: true } })
const copy = computed(() => props.language === 'ko' ? {
  paragraphs: [
    'AX Solution은 산업 현장에 인공지능을 도입하는 기업의 기술 파트너입니다.\n제조, 금융, 반도체, 제약 분야에서 각 산업의 특성에 맞는 AI 솔루션을 제공합니다.',
    '제조 현장에서는 제품별 수요를 예측하고, 재고와 설비 가동 시간을 고려해 생산 일정을 세웁니다.\n주문량이나 납기가 바뀌면 담당자는 여러 생산 계획을 비교하고\n어떤 라인에서 언제, 얼마나 생산할지 결정할 수 있습니다.',
    '생산이 시작되면 계획과 실적을 비교하고 공정별 불량률을 살핍니다.\n현장 담당자가 문제를 조기에 발견하고 다음 생산 계획에 개선 사항을 반영하도록 돕습니다.',
  ],
  representatives: '대표자',
  founded: '설립일',
  business: '사업영역',
  services: '산업별 AI 솔루션 및 자율제조 서비스',
  gallery: '업무 공간 예시',
  previous: '이전 사진',
  next: '다음 사진',
  pause: '사진 자동 넘김 일시정지',
  play: '사진 자동 넘김 시작',
  message: '현장의 경험에 AI를 더해\n고객과 함께 자율제조의 미래를 만듭니다.',
} : {
  paragraphs: [
    'AX Solution helps companies bring AI into their daily operations.\nWe develop solutions for manufacturing, finance, semiconductors and pharmaceuticals.',
    'In manufacturing, we forecast demand by product and build production schedules around inventory and equipment availability. When orders or deadlines change, planners can compare schedules and decide what to produce, on which line and when.',
    'Once production begins, teams can compare output against targets and track defect rates at each stage. This helps them spot problems early and improve the next production plan.',
  ],
  representatives: 'Representatives',
  founded: 'Founded',
  business: 'Business areas',
  services: 'Industry-specific AI solutions and autonomous manufacturing services',
  gallery: 'Illustrative workspace photos',
  previous: 'Previous photo',
  next: 'Next photo',
  pause: 'Pause slideshow',
  play: 'Play slideshow',
  message: 'Together with our customers, we combine hands-on experience\nand AI to shape the future of autonomous manufacturing.',
})

// Unsplash originals, in display order
// https://images.unsplash.com/photo-1497366811353-6870744d04b2
// https://images.unsplash.com/photo-1524758631624-e2822e304c36
// https://images.unsplash.com/photo-1497366754035-f200968a6e72
// https://images.unsplash.com/photo-1521737711867-e3b97375f902
// https://images.unsplash.com/photo-1497366216548-37526070297c
const photos = [
  { id: 'meeting', ko: '큰 창을 마주한 회의실', en: 'Meeting room with floor-to-ceiling windows' },
  { id: 'lounge', ko: '햇빛이 드는 사무실 라운지', en: 'Sunlit office lounge' },
  { id: 'hall', ko: '유리 벽 회의실을 잇는 복도', en: 'Hallway between glass-walled meeting rooms' },
  { id: 'collaboration', ko: '노트북으로 자료를 검토하는 팀', en: 'Team reviewing data on laptops' },
  { id: 'lobby', ko: '사무실 로비와 휴게 공간', en: 'Office lobby and break area' },
]

const { gallery, paused, onScroll, moveGallery, togglePlayback } =
  usePhotoGallery(photos.length, width => width > 760 ? 1 : 0)
</script>

<template>
  <main class="company-overview">
    <div class="intro">
      <h1>About</h1>
      <div class="profile">
        <p v-for="paragraph in copy.paragraphs" :key="paragraph">{{ paragraph }}</p>
        <dl>
          <dt>{{ copy.representatives }}</dt>
          <dd lang="ko">황성보, 이동수</dd>
          <dt>{{ copy.founded }}</dt>
          <dd><time datetime="2026-12-24">2026.12.24</time></dd>
          <dt>{{ copy.business }}</dt>
          <dd>{{ copy.services }}</dd>
        </dl>
      </div>
    </div>

    <section class="gallery" :aria-label="copy.gallery">
      <div
        ref="gallery" class="photos" tabindex="0"
        @scroll="onScroll"
        @keydown.left.prevent="moveGallery(-1)"
        @keydown.right.prevent="moveGallery(1)"
      >
        <template v-for="set in 3" :key="set">
          <img
            v-for="photo in photos" :key="photo.id"
            :src="'/images/company-' + photo.id + '.jpg'" :alt="set === 2 ? photo[language] : ''"
            width="1100" height="660"
          >
        </template>
      </div>
      <button type="button" :aria-label="copy.previous" @click="moveGallery(-1)">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4 7 12l8 8" /></svg>
      </button>
      <button class="playback" type="button" :aria-label="paused ? copy.play : copy.pause" @click="togglePlayback">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path v-if="paused" d="M7 4 20 12 7 20Z" fill="currentColor" />
          <path v-else d="M8 4v16M16 4v16" stroke-width="4" />
        </svg>
      </button>
      <button type="button" :aria-label="copy.next" @click="moveGallery(1)">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 4 8 8-8 8" /></svg>
      </button>
    </section>

    <p class="vision">{{ copy.message }}</p>
  </main>
</template>

<style scoped>
.company-overview {
  --gutter: max(24px, 2.6vw, (100% - 1324px) / 2);
  min-height: 100vh;
  padding: clamp(108px, 9vw, 148px) 0 clamp(80px, 10vw, 160px);
  background: #fff;
  color: #090909;
  font-family: Arial, "Noto Sans KR", "Malgun Gothic", sans-serif;
  word-break: keep-all;
  overflow-wrap: anywhere;
}

.intro {
  display: grid;
  grid-template-columns: 30.2% 1fr;
  margin: 0 var(--gutter);
}

h1 {
  margin: 0;
  font-size: clamp(54px, 5.2vw, 74px);
  line-height: 1;
  letter-spacing: -0.04em;
}

.profile {
  padding-top: 10px;
  font-size: clamp(17px, 1.4vw, 19px);
  line-height: 1.8;
  letter-spacing: -0.04em;
}

.profile p {
  margin: 0;
  color: #222;
  text-wrap: pretty;
}

.profile p + p {
  margin-top: 1.8em;
}

@media (min-width: 1280px) {
  .profile p {
    white-space: pre-line;
  }
}

dl {
  display: grid;
  grid-template-columns: clamp(142px, 13vw, 180px) 1fr;
  row-gap: 20px;
  margin: 60px 0 0;
  line-height: 1.6;
}

dl::before {
  content: "";
  grid-column: 1 / -1;
  width: 40px;
  height: 3px;
  margin-bottom: 10px;
  background: #ff8000;
}

dt {
  font-weight: 700;
}

dd {
  margin: 0;
}

.gallery {
  position: relative;
  margin-block: clamp(72px, 11vw, 152px);
}

.photos {
  display: flex;
  gap: clamp(14px, 2vw, 28px);
  overflow-x: auto;
  scroll-snap-type: x mandatory;
  scroll-behavior: smooth;
  scrollbar-width: none;
}

.photos img {
  flex: none;
  width: min(82vw, max(500px, 32vw));
  height: auto;
  scroll-snap-align: center;
  object-fit: cover;
}

.gallery button {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border: 0;
  border-radius: 50%;
  background: #0009;
  color: white;
  opacity: 0;
  transition: opacity 150ms;
}

.gallery button:first-of-type { left: 16px; }
.gallery button:last-of-type { right: 16px; }
.gallery .playback {
  top: auto;
  right: 16px;
  bottom: 12px;
  transform: none;
}
.gallery:hover button, .gallery:focus-within button { opacity: 1; }

.gallery svg {
  width: 22px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
}

.vision {
  margin: 0 var(--gutter);
  font-size: clamp(24px, 3vw, 32px);
  font-weight: 700;
  line-height: 1.45;
  letter-spacing: -0.05em;
  white-space: pre-line;
  text-wrap: balance;
}

@media (max-width: 760px) {
  .intro {
    grid-template-columns: 1fr;
    gap: 26px;
  }

  .profile {
    padding: 0;
    font-size: 16px;
  }

  .profile p + p {
    margin-top: 1.4em;
  }

  dl {
    margin-top: 38px;
    grid-template-columns: 28% 1fr;
    row-gap: 14px;
  }

  dl:lang(en) {
    grid-template-columns: 1fr;
    row-gap: 4px;
  }

  dt:lang(en) {
    margin-top: 12px;
  }
}

@media (hover: none) {
  .gallery button:not(.playback) { display: none; }
  .gallery .playback { opacity: 1; }
}
</style>
