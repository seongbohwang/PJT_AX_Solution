<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { menuPages, menuSections } from './menuPages'
import FinanceAX from './finance/FinanceAX.vue'

const route = useRoute()
const router = useRouter()
const menuOpen = ref(false)
const expandedMenu = ref('')
const languageMenuOpen = ref(false)
const language = ref('ko')
const chatOpen = ref(false)
const message = ref('')
const messages = ref([])
const input = ref(null)
const sending = ref(false)
const activeSlideIndex = ref(0)
const autoPlayPaused = ref(false)
let slideshowTimer

const slides = [
  {
    id: 'manufacturing',
    image: '/images/hero-manufacturing.jpg',
    accent: '#eab308',
    accentHover: '#ca8a04',
    accentForeground: '#fff',
    label: 'manufacturingLabel',
    kicker: 'manufacturingKicker',
    line1: 'manufacturingLine1',
    line2: 'manufacturingLine2',
  },
  {
    id: 'finance',
    image: '/images/hero-finance.jpg',
    accent: '#15803d',
    accentHover: '#166534',
    accentForeground: '#fff',
    label: 'financeLabel',
    kicker: 'financeKicker',
    line1: 'financeLine1',
    line2: 'financeLine2',
  },
  {
    id: 'semiconductor',
    image: '/images/hero-semiconductor.jpg',
    accent: '#7c3aed',
    accentHover: '#6d28d9',
    accentForeground: '#fff',
    label: 'semiconductorLabel',
    kicker: 'semiconductorKicker',
    line1: 'semiconductorLine1',
    line2: 'semiconductorLine2',
  },
  {
    id: 'pharma',
    image: '/images/hero-pharma.jpg',
    accent: '#0f766e',
    accentHover: '#115e59',
    accentForeground: '#fff',
    label: 'pharmaLabel',
    kicker: 'pharmaKicker',
    line1: 'pharmaLine1',
    line2: 'pharmaLine2',
  },
]

const currentSlide = computed(() => slides[activeSlideIndex.value])
const slideNumber = computed(() => String(activeSlideIndex.value + 1).padStart(2, '0'))
const currentPage = computed(() => menuPages[route.name] || null)
const isHomePage = computed(() => route.name === 'home')

const text = {
  ko: {
    brand: 'AX Solution',
    language: '언어 선택',
    siteMenu: '전체 메뉴',
    menuNavigation: '사이트 메뉴',
    home: '홈',
    pageTitle: 'AX Solution | AI 솔루션',
    openMenu: '전체 메뉴 열기',
    closeMenu: '메뉴 닫기',
    manufacturingLabel: '제조',
    manufacturingKicker: '스마트 제조를 위한 AX 솔루션',
    manufacturingLine1: '제조의 내일을 바꾸는',
    manufacturingLine2: '지능형 AX 솔루션',
    financeLabel: '금융',
    financeKicker: '더 민첩하고 안전한 금융 서비스',
    financeLine1: '금융의 새로운 가능성을 여는',
    financeLine2: 'AI 기반 AX 솔루션',
    semiconductorLabel: '반도체',
    semiconductorKicker: '정밀한 데이터와 지능형 공정',
    semiconductorLine1: '반도체 혁신을 가속하는',
    semiconductorLine2: 'AI 기반 AX 솔루션',
    pharmaLabel: '제약',
    pharmaKicker: '연구부터 생산까지 더 스마트하게',
    pharmaLine1: '생명과학의 미래를 연결하는',
    pharmaLine2: '제약 AX 솔루션',
    explore: '솔루션 알아보기',
    talk: 'AI와 대화하기',
    chatTitle: 'AI 상담',
    chatSubtitle: '무엇이든 편하게 물어보세요',
    chatIntro: '안녕하세요. 어떤 도움이 필요하신가요?',
    messageLabel: '메시지',
    messagePlaceholder: '메시지를 입력하세요',
    closeChat: '상담창 닫기',
    sendMessage: '메시지 전송',
    csrfError: '인증 정보를 가져오지 못했습니다.',
    requestError: '요청에 실패했습니다.',
    menuAi: 'AI 솔루션',
    menuIndustry: '산업별 솔루션',
    menuInsights: 'AI 인사이트',
    menuNews: '뉴스 & 이벤트',
    menuCompany: '회사 소개',
    financeAX: '금융 AX',
    productionAX: '생산 AX',
    semiconductorAX: '반도체 AX',
    pharmaAX: '제약 AX',
    manufacturing: '제조',
    finance: '금융',
    semiconductor: '반도체',
    pharma: '제약',
    financeAXDescription: '금융 데이터와 AI를 연결해 심사·상담·리스크 관리 등 핵심 업무의 속도와 정확도를 높입니다.',
    productionAXDescription: '생산 현장의 데이터를 분석해 계획, 품질, 설비 운영을 최적화합니다.',
    semiconductorAXDescription: '정밀한 공정 데이터와 AI를 활용해 수율 향상과 제조 운영 효율화를 지원합니다.',
    pharmaAXDescription: '연구부터 생산·품질까지 데이터를 연결해 제약 운영의 효율과 추적성을 높입니다.',
    manufacturingDescription: '제조 현장 전반의 데이터를 연결해 생산성, 품질, 설비 운영을 개선합니다.',
    financeDescription: '고객과 시장 데이터를 바탕으로 더 민첩하고 안전한 금융 서비스를 구현합니다.',
    semiconductorDescription: '정밀 공정 데이터를 활용해 반도체 생산의 수율과 운영 효율을 높입니다.',
    pharmaDescription: '연구·품질·생산 과정의 데이터를 연결해 제약 산업의 혁신을 지원합니다.',
    technology: '기술 이야기',
    caseStudies: '도입 사례',
    resources: '자료실',
    latestNews: '새 소식',
    events: '이벤트',
    companyOverview: '회사 개요',
    contact: '문의하기',
    technologyDescription: '산업 현장에서 활용되는 AI·데이터·AX 기술과 트렌드를 소개합니다.',
    caseStudiesDescription: 'AX 솔루션을 적용한 프로젝트의 과제, 접근 방식, 성과를 확인합니다.',
    resourcesDescription: 'AX 도입과 운영에 참고할 가이드, 보고서, 자료를 제공합니다.',
    latestNewsDescription: 'AX Solution의 최신 소식과 주요 업데이트를 확인합니다.',
    eventsDescription: '세미나, 컨퍼런스, 웨비나 등 예정된 행사와 참여 방법을 확인합니다.',
    companyOverviewDescription: 'AX Solution의 비전과 전문성, 사업 영역을 소개합니다.',
    contactDescription: 'AX 전환과 솔루션 도입에 관한 문의를 남길 수 있습니다.',
    backHome: '메인으로 돌아가기',
    notFoundTitle: '페이지를 찾을 수 없습니다',
    notFoundDescription: '요청하신 페이지가 없거나 주소가 변경되었습니다.',
    previousSlide: '이전 배경',
    nextSlide: '다음 배경',
    pauseSlides: '배경 자동 전환 일시정지',
    playSlides: '배경 자동 전환 재개',
    selectSlide: '배경 선택',
  },
  en: {
    brand: 'AX Solution',
    language: 'Select language',
    siteMenu: 'Main menu',
    menuNavigation: 'Site navigation',
    home: 'Home',
    pageTitle: 'AX Solution | AI Solutions',
    openMenu: 'Open menu',
    closeMenu: 'Close menu',
    manufacturingLabel: 'Manufacturing',
    manufacturingKicker: 'AX solutions for smart manufacturing',
    manufacturingLine1: 'Transforming the future',
    manufacturingLine2: 'of manufacturing',
    financeLabel: 'Finance',
    financeKicker: 'More agile and secure financial services',
    financeLine1: 'Unlocking new possibilities',
    financeLine2: 'for financial services',
    semiconductorLabel: 'Semiconductors',
    semiconductorKicker: 'Precision data. Intelligent processes.',
    semiconductorLine1: 'Accelerating semiconductor',
    semiconductorLine2: 'innovation with AI',
    pharmaLabel: 'Pharmaceuticals',
    pharmaKicker: 'Smarter research and manufacturing',
    pharmaLine1: 'Connecting the future',
    pharmaLine2: 'of life sciences',
    explore: 'Explore solutions',
    talk: 'Talk to AI',
    chatTitle: 'AI Assistant',
    chatSubtitle: 'Ask us anything',
    chatIntro: 'Hello! How can I help you today?',
    messageLabel: 'Message',
    messagePlaceholder: 'Type your message',
    closeChat: 'Close assistant',
    sendMessage: 'Send message',
    csrfError: 'Could not retrieve authentication details.',
    requestError: 'The request failed.',
    menuAi: 'AI Solutions',
    menuIndustry: 'Industry Solutions',
    menuInsights: 'AI Insights',
    menuNews: 'News & Events',
    menuCompany: 'About Us',
    financeAX: 'Finance AX',
    productionAX: 'Production AX',
    semiconductorAX: 'Semiconductor AX',
    pharmaAX: 'Pharma AX',
    manufacturing: 'Manufacturing',
    finance: 'Finance',
    semiconductor: 'Semiconductors',
    pharma: 'Pharmaceuticals',
    financeAXDescription: 'Connect financial data and AI to improve the speed and accuracy of lending, customer service, and risk operations.',
    productionAXDescription: 'Analyze production data to optimize planning, quality, and equipment operations.',
    semiconductorAXDescription: 'Use precise process data and AI to improve yield and manufacturing efficiency.',
    pharmaAXDescription: 'Connect research, quality, and production data to improve efficiency and traceability.',
    manufacturingDescription: 'Connect factory data to improve productivity, quality, and equipment operations.',
    financeDescription: 'Use customer and market data to deliver more agile and secure financial services.',
    semiconductorDescription: 'Apply precise process data to improve semiconductor yield and operational efficiency.',
    pharmaDescription: 'Connect research, quality, and production workflows to support pharmaceutical innovation.',
    technology: 'Technology Insights',
    caseStudies: 'Customer Stories',
    resources: 'Resources',
    latestNews: 'News',
    events: 'Events',
    companyOverview: 'Company Overview',
    contact: 'Contact',
    technologyDescription: 'Explore AI, data, and AX technologies and trends shaping modern industries.',
    caseStudiesDescription: 'Learn about the challenges, approaches, and outcomes of AX projects.',
    resourcesDescription: 'Browse guides, reports, and materials for adopting and operating AX solutions.',
    latestNewsDescription: 'Read the latest news and updates from AX Solution.',
    eventsDescription: 'Find upcoming seminars, conferences, webinars, and ways to participate.',
    companyOverviewDescription: 'Learn about AX Solution’s vision, expertise, and business areas.',
    contactDescription: 'Get in touch about AX transformation and solution adoption.',
    backHome: 'Back to home',
    notFoundTitle: 'Page not found',
    notFoundDescription: 'The page may have moved or the address may be incorrect.',
    previousSlide: 'Previous background',
    nextSlide: 'Next background',
    pauseSlides: 'Pause background rotation',
    playSlides: 'Resume background rotation',
    selectSlide: 'Show background',
  },
}

const slideLabels = computed(() => slides.map((slide) => t(slide.label)))

function t(key) {
  return text[language.value][key]
}

function setLanguage(value) {
  language.value = value
  languageMenuOpen.value = false
}

watch(menuOpen, (isOpen) => {
  document.body.classList.toggle('menu-is-open', isOpen)
})

watch(
  [language, () => route.fullPath],
  () => {
    document.documentElement.lang = language.value
    document.title = currentPage.value
      ? `${t(currentPage.value.title)} | ${t('brand')}`
      : route.name === 'notFound'
        ? `${t('notFoundTitle')} | ${t('brand')}`
        : t('pageTitle')
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  document.body.classList.remove('menu-is-open')
  window.clearInterval(slideshowTimer)
})

onMounted(() => {
  slides.slice(1).forEach(({ image }) => {
    const preload = new Image()
    preload.src = image
  })

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    autoPlayPaused.value = true
    return
  }

  slideshowTimer = window.setInterval(() => {
    if (isHomePage.value && !autoPlayPaused.value && !menuOpen.value && !chatOpen.value) {
      showSlide(activeSlideIndex.value + 1)
    }
  }, 6500)
})

function showSlide(index) {
  activeSlideIndex.value = (index + slides.length) % slides.length
}

function toggleMenu(id) {
  expandedMenu.value = expandedMenu.value === id ? '' : id
}

function openSolutions() {
  expandedMenu.value = 'ai'
  menuOpen.value = true
}

function navigateToPage(key) {
  router.push(menuPages[key].path)
  menuOpen.value = false
}

function navigateHome() {
  router.push('/')
  menuOpen.value = false
}

function getCookie(name) {
  const cookie = document.cookie
    .split('; ')
    .find((item) => item.startsWith(`${name}=`))
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
}

async function sendMessage() {
  const text = message.value.trim()
  if (!text || sending.value) return

  messages.value.push({ role: 'user', content: text })
  message.value = ''
  sending.value = true
  await nextTick()
  scrollToLatest()

  try {
    const csrfResponse = await fetch('/api/csrf/')
    if (!csrfResponse.ok) throw new Error(t('csrfError'))

    const response = await fetch('/api/chat/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCookie('csrftoken'),
      },
      body: JSON.stringify({ message: text, language: language.value }),
    })
    const data = await response.json()
    if (!response.ok) throw new Error(data.error || t('requestError'))
    messages.value.push({ role: 'assistant', content: data.answer })
  } catch (error) {
    messages.value.push({
      role: 'assistant',
      content: error instanceof Error ? error.message : t('requestError'),
    })
  } finally {
    sending.value = false
    await nextTick()
    scrollToLatest()
  }
}

function scrollToLatest() {
  const panel = document.querySelector('.chat-messages')
  if (panel) panel.scrollTop = panel.scrollHeight
}

function focusChatInput() {
  nextTick(() => input.value?.focus())
}
</script>

<template>
  <div
    class="site-shell"
    :style="{
      '--accent': currentSlide.accent,
      '--accent-hover': currentSlide.accentHover,
      '--accent-foreground': currentSlide.accentForeground,
    }"
    @keydown.esc.window="menuOpen = false; languageMenuOpen = false"
  >
    <header class="site-header">
      <a class="wordmark" href="/" :aria-label="`${t('brand')} ${t('home')}`" @click.prevent="navigateHome">
        AX <span>Solution</span>
      </a>
      <div class="header-actions">
        <div class="language-picker">
          <button
            class="language-button"
            type="button"
            :aria-label="t('language')"
            :aria-expanded="languageMenuOpen"
            aria-haspopup="menu"
            @click="languageMenuOpen = !languageMenuOpen"
          >
            <span>{{ language === 'ko' ? 'KR' : 'EN' }}</span>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="9"></circle>
              <path d="M3.5 12h17M12 3c2.4 2.4 3.5 5.4 3.5 9s-1.1 6.6-3.5 9c-2.4-2.4-3.5-5.4-3.5-9S9.6 3.6 12 3Z"></path>
            </svg>
          </button>
          <div v-if="languageMenuOpen" class="language-menu" role="menu">
            <button type="button" role="menuitem" @click="setLanguage('ko')">한국어</button>
            <button type="button" role="menuitem" @click="setLanguage('en')">English</button>
          </div>
        </div>
        <button
          class="menu-button"
          type="button"
          :aria-label="t('openMenu')"
          :aria-expanded="menuOpen"
          @click="menuOpen = true"
        >
          <span></span>
          <span></span>
          <span></span>
        </button>
      </div>
    </header>

    <main v-if="isHomePage" class="hero">
      <Transition name="hero-image" mode="out-in">
        <div
          :key="currentSlide.id"
          class="hero-scene-image"
          :style="{ backgroundImage: `url('${currentSlide.image}')` }"
          aria-hidden="true"
        ></div>
      </Transition>
      <div class="hero-shade" aria-hidden="true"></div>

      <section
        class="hero-copy"
        aria-labelledby="hero-title"
        :aria-label="`${t(currentSlide.line1)} ${t(currentSlide.line2)}`"
      >
        <p class="hero-kicker">{{ t(currentSlide.kicker) }}</p>
        <h1 id="hero-title">{{ t(currentSlide.line1) }}<br>{{ t(currentSlide.line2) }}</h1>
        <div class="hero-links">
          <button class="hero-link primary-link" type="button" @click="openSolutions">
            {{ t('explore') }}
            <span aria-hidden="true">↗</span>
          </button>
          <button class="hero-link" type="button" @click="chatOpen = true; focusChatInput()">
            {{ t('talk') }}
            <span aria-hidden="true">＋</span>
          </button>
        </div>
      </section>

      <div class="slide-controls" :aria-label="t('selectSlide')">
        <div class="slide-control-actions">
          <button type="button" class="slide-arrow" :aria-label="t('previousSlide')" @click="showSlide(activeSlideIndex - 1)">
            ‹
          </button>
          <div class="slide-dots">
            <button
              v-for="(label, index) in slideLabels"
              :key="label"
              type="button"
              :class="{ active: activeSlideIndex === index }"
              :aria-label="`${t('selectSlide')} ${label}`"
              :aria-current="activeSlideIndex === index ? 'true' : undefined"
              @click="showSlide(index)"
            ></button>
          </div>
          <span class="slide-count">{{ slideNumber }} / 04</span>
          <button
            type="button"
            class="slide-arrow"
            :aria-label="autoPlayPaused ? t('playSlides') : t('pauseSlides')"
            :aria-pressed="autoPlayPaused"
            @click="autoPlayPaused = !autoPlayPaused"
          >
            {{ autoPlayPaused ? '▶' : 'Ⅱ' }}
          </button>
          <button type="button" class="slide-arrow" :aria-label="t('nextSlide')" @click="showSlide(activeSlideIndex + 1)">
            ›
          </button>
        </div>
      </div>

    </main>

    <main v-else class="content-page">
      <FinanceAX
        v-if="route.name === 'financeAX'"
        :language="language"
        @home="navigateHome"
        @menu="menuOpen = true"
        @chat="chatOpen = true; focusChatInput()"
      />
      <article v-else-if="currentPage" class="page-content">
        <nav class="page-breadcrumb" :aria-label="t('menuNavigation')">
          <a href="/" @click.prevent="navigateHome">{{ t('home') }}</a>
          <span aria-hidden="true">/</span>
          <span>{{ t(currentPage.section) }}</span>
        </nav>
        <p class="page-category">{{ t(currentPage.section) }}</p>
        <h1 class="page-title">{{ t(currentPage.title) }}</h1>
        <p class="page-description">{{ t(currentPage.description) }}</p>
        <div class="page-actions">
          <button class="hero-link primary-link" type="button" @click="navigateHome">
            {{ t('backHome') }}
            <span aria-hidden="true">↗</span>
          </button>
          <button class="hero-link" type="button" @click="menuOpen = true">
            {{ t('siteMenu') }}
            <span aria-hidden="true">＋</span>
          </button>
        </div>
      </article>
      <article v-else class="page-content">
        <p class="page-category">{{ t('brand') }}</p>
        <h1 class="page-title">{{ t('notFoundTitle') }}</h1>
        <p class="page-description">{{ t('notFoundDescription') }}</p>
        <div class="page-actions">
          <button class="hero-link primary-link" type="button" @click="navigateHome">
            {{ t('backHome') }}
            <span aria-hidden="true">↗</span>
          </button>
        </div>
      </article>
    </main>

    <Transition name="menu">
      <div v-if="menuOpen" class="menu-overlay" role="dialog" aria-modal="true" :aria-label="t('siteMenu')">
        <header class="menu-header">
          <a
            class="wordmark menu-wordmark"
            href="/"
            :aria-label="`${t('brand')} ${t('home')}`"
            @click.prevent="navigateHome"
          >
            AX <span>Solution</span>
          </a>
          <button class="close-button" type="button" :aria-label="t('closeMenu')" @click="menuOpen = false">
            <span></span>
            <span></span>
          </button>
        </header>

        <nav class="menu-list" :aria-label="t('menuNavigation')">
          <section v-for="section in menuSections" :key="section.id" class="menu-section">
            <button
              class="menu-section-button"
              type="button"
              :aria-expanded="expandedMenu === section.id"
              @click="toggleMenu(section.id)"
            >
              <span>{{ t(section.title) }}</span>
              <svg
                :class="{ rotated: expandedMenu === section.id }"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path d="m6 9 6 6 6-6"></path>
              </svg>
            </button>
            <div v-if="expandedMenu === section.id" class="menu-subitems">
              <a
                v-for="link in section.links"
                :key="link"
                :href="menuPages[link].path"
                @click.prevent="navigateToPage(link)"
              >
                {{ t(link) }}
              </a>
            </div>
          </section>
        </nav>
      </div>
    </Transition>

    <div v-if="chatOpen" class="chat-widget" role="dialog" aria-modal="false" :aria-label="t('chatTitle')">
      <header class="chat-widget-header">
        <div>
          <strong>{{ t('chatTitle') }}</strong>
          <span>{{ t('chatSubtitle') }}</span>
        </div>
        <button type="button" :aria-label="t('closeChat')" @click="chatOpen = false">×</button>
      </header>
      <div class="chat-messages" aria-live="polite">
        <p v-if="messages.length === 0" class="chat-intro">
          {{ t('chatIntro') }}
        </p>
        <div
          v-for="(item, index) in messages"
          :key="index"
          :class="['chat-message', item.role]"
        >
          {{ item.content }}
        </div>
      </div>
      <form class="chat-form" @submit.prevent="sendMessage">
        <label class="sr-only" for="chat-message">{{ t('messageLabel') }}</label>
        <textarea
          id="chat-message"
          ref="input"
          v-model="message"
          rows="1"
          :placeholder="t('messagePlaceholder')"
          @keydown.enter.exact.prevent="sendMessage"
        ></textarea>
        <button type="submit" :disabled="sending" :aria-label="t('sendMessage')">↑</button>
      </form>
    </div>
  </div>
</template>
