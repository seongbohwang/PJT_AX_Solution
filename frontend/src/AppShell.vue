<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CompanyOverview from './components/CompanyOverview.vue'
import DisclosurePage from './components/DisclosurePage.vue'
import EventsPage from './components/EventsPage.vue'
import IndustryPage from './components/IndustryPage.vue'
import ProductionAxAssistant from './components/ProductionAxAssistant.vue'
import ProductionLogisticsWorkspace from './components/ProductionLogisticsWorkspace.vue'
import ProductionSchedulerWorkspace from './components/ProductionSchedulerWorkspace.vue'
import SolutionMenu from './components/SolutionMenu.vue'
import TechnologyPage from './components/TechnologyPage.vue'
import { menuPages, menuSections } from './menuPages'
import FinanceAX from './finance/FinanceAX.vue'

const route = useRoute()
const router = useRouter()
const menuOpen = ref(false)
const expandedMenu = ref('')
const languageMenuOpen = ref(false)
const language = ref('ko')
const chatOpen = ref(false)
const chatTrigger = ref(null)
const chatMessages = ref(null)
const message = ref('')
const messages = ref([])
const input = ref(null)
const sending = ref(false)
const activeSlideIndex = ref(0)
const autoPlayPaused = ref(false)
let slideshowTimer

const solutionLinks = menuSections.find(section => section.id === 'ai').links
const slides = [
  {
    id: 'manufacturing',
    image: '/images/smart-factory.png?v=742163f3',
    coverPosition: 'center 64%',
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
    image: menuPages.financeAX.hero.image,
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
    image: menuPages.semiconductorAX.hero.image,
    coverPosition: '83% center',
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
    image: menuPages.pharmaAX.hero.image,
    coverPosition: 'center 72%',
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
const industry = computed(() => slides.find(({ id }) => id === route.name))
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
    chatGreeting: '안녕하세요!',
    chatIntro: '무엇을 도와드릴까요?',
    chatQuestions: ['어떤 AI 솔루션이 있나요?', '생산 AX는 어떻게 활용하나요?', 'AI 도입은 어디서부터 시작하나요?'],
    chatPending: '답변을 작성하고 있어요…',
    messageLabel: '메시지',
    messagePlaceholder: '메시지를 입력하세요',
    closeChat: '상담창 닫기',
    sendMessage: '메시지 전송',
    csrfError: '인증 정보를 가져오지 못했습니다.',
    requestError: '요청에 실패했습니다.',
    menuAi: 'AI 솔루션',
    menuIndustry: '산업별 솔루션',
    menuInsights: 'AI 인사이트',
    menuNews: '새소식 & 이벤트',
    menuCompany: '회사 소개',
    financeAX: '금융 AX',
    productionAX: '생산 AX',
    semiconductorAX: '반도체 AX',
    pharmaAX: '제약 AX',
    manufacturing: '제조',
    finance: '금융',
    semiconductor: '반도체',
    pharma: '제약',
    productionHeroKicker: '자율제조 솔루션',
    productionHeroTitle: '생산 AX',
    productionHeroSubtitle: 'Factory AX',
    productionPlanAction: '생산 계획',
    productionLogisticsAction: '물류 시스템',
    productionAXBackAction: '생산 AX로 돌아가기',
    productionAboutTitle: '생산 AX란?',
    productionAboutLead: '생산공장을 스스로 운영하는 자율제조 솔루션',
    productionFeatureImageAlt: '산업용 로봇이 작업하는 제조 공장',
    productionSchedulePageTitle: '생산 계획',
    productionSchedulePageDescription: '생산 조건을 프롬프트로 입력하고 AI 생산 계획을 확인합니다.',
    productionLogisticsPageTitle: '생산 물류 시스템',
    openSchedulingDashboard: '생산 계획 열기',
    openProductionLogistics: '생산 물류 시스템 열기',
    dashboardSample: '예시 데이터',
    dashboardToday: '오늘',
    dashboardAttainment: '생산 계획 달성률',
    dashboardCompleted: '완료',
    dashboardInProgress: '진행 중',
    dashboardDelayed: '지연',
    dashboardProductionSummary: '생산 현황',
    dashboardPlannedUnits: '계획 수량',
    dashboardActualUnits: '실적 수량',
    dashboardCompletedOrders: '완료 오더',
    dashboardRemainingOrders: '잔여 오더',
    dashboardOrderStatus: '생산 오더 현황',
    dashboardProcessRate: '공정별 가동률',
    dashboardPlanVsActual: '라인별 계획 대비 실적',
    dashboardProductionTrend: '시간대별 생산 추이',
    dashboardLineOne: '1호 라인',
    dashboardLineTwo: '2호 라인',
    dashboardLineThree: '3호 라인',
    dashboardLineFour: '4호 라인',
    financeAXDescription: '금융 데이터와 AI를 연결해 심사·상담·리스크 관리 등 핵심 업무의 속도와 정확도를 높입니다.',
    productionAXDescription: '생산 현장의 데이터를 분석해 계획, 품질, 설비 운영을 최적화합니다.',
    semiconductorAXDescription: '정밀한 공정 데이터와 AI를 활용해 수율 향상과 제조 운영 효율화를 지원합니다.',
    pharmaAXDescription: '연구부터 생산·품질까지 데이터를 연결해 제약 운영의 효율과 추적성을 높입니다.',
    productionDefinitionDescription: '설비, 공정, 라인, 공장 데이터를 AI와 Digital Twin으로 연결해 생산 현장이 스스로 인지·판단·제어하는 자율제조 체계를 구축합니다.',
    productionServicesTitle: '2. 생산 AX 서비스',
    productionServicesDescription: '생산 계획과 공정 모니터링, 품질 분석, 설비 운영을 데이터 기반으로 지원해 현장의 의사결정과 실행을 돕습니다.',
    productionPlanTitle: '2.1 생산 스케줄링 계획 서비스',
    productionPlanDescription: '수요, 자재, 설비 가용성과 생산능력을 함께 고려해 실행 가능한 생산 계획과 일정을 수립합니다.',
    productionLogisticsTitle: '2.2 생산 물류 시스템',
    productionLogisticsDescription: '자재와 제품의 이동, 재고, 공급 흐름을 연결해 생산 현장 물류를 조율하고 대기와 지연을 줄입니다.',
    productionDataStandardizationTitle: '3. 생산 제조 데이터 표준화',
    productionDataStandardizationDescription: '서로 다른 설비와 시스템의 데이터를 공통된 의미와 관계로 정리해 분석 및 AI 활용의 기반을 마련합니다.',
    semanticTitle: '3.1 Semantic',
    semanticDescription: '설비 태그, 공정 변수, 품질 지표에 업무 맥락과 의미를 부여해 데이터가 무엇을 나타내는지 일관되게 해석하도록 합니다.',
    ontologyTitle: '3.2 Ontology',
    ontologyDescription: '설비·공정·제품·품질 등 핵심 개념과 관계를 구조화해 데이터 간 연결과 지식 추론이 가능하도록 모델링합니다.',
    aasTitle: '3.3 AAS (Asset Administration Shell) 글로벌 제조 표준화',
    aasDescription: 'AAS는 설비·제품 등 자산 정보를 표준 구조로 디지털 표현하는 산업 표준입니다. 식별 정보, 기술 데이터, 문서와 관계를 정해진 서브모델로 구성해 공급사·공장·시스템 간 정보 교환과 연계를 지원합니다.',
    manufacturingDescription: '주문과 설비 데이터를 연결해 생산 순서를 조정하고 품질 이상을 추적합니다.',
    financeDescription: '거래 흐름에서 이상 징후를 찾고 금융 업무에 필요한 규정과 근거를 짚어냅니다.',
    semiconductorDescription: '웨이퍼 측정값과 장비 이력을 비교해 공정 편차의 원인을 좁혀갑니다.',
    pharmaDescription: '의약품 검사 영상과 제조 기록을 연결해 품질 판단의 근거를 추적합니다.',
    technology: '기술 이야기',
    resources: '자료실',
    latestNews: '새 소식',
    events: '이벤트',
    companyOverview: '회사 개요',
    contact: '문의하기',
    technologyDescription: '기상 관측부터 로봇 공학까지, AI 연구의 원리와 발견을 소개합니다.',
    resourcesDescription: 'AX 도입과 운영에 참고할 가이드, 보고서, 자료를 제공합니다.',
    latestNewsDescription: 'AX Solution의 공시자료를 확인합니다.',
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
    chatGreeting: 'Hello!',
    chatIntro: 'How can I help you?',
    chatQuestions: ['What AI solutions do you offer?', 'How can I use Production AX?', 'How do I get started with AI?'],
    chatPending: 'Writing a reply…',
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
    productionHeroKicker: 'Autonomous Manufacturing Solution',
    productionHeroTitle: 'Production AX',
    productionHeroSubtitle: 'Factory AX',
    productionPlanAction: 'Production Plan',
    productionLogisticsAction: 'Logistics System',
    productionAXBackAction: 'Back to Production AX',
    productionAboutTitle: 'What is Production AX?',
    productionAboutLead: 'An autonomous solution for self-operating factories',
    productionFeatureImageAlt: 'Industrial robots operating on a manufacturing floor',
    productionSchedulePageTitle: 'Production Plan',
    productionSchedulePageDescription: 'Describe production requirements in a prompt and review an AI-generated production plan.',
    productionLogisticsPageTitle: 'Production Logistics System',
    openSchedulingDashboard: 'Open production plan',
    openProductionLogistics: 'Open production logistics system',
    dashboardSample: 'Sample data',
    dashboardToday: 'Today',
    dashboardAttainment: 'Plan attainment',
    dashboardCompleted: 'Completed',
    dashboardInProgress: 'In progress',
    dashboardDelayed: 'Delayed',
    dashboardProductionSummary: 'Production overview',
    dashboardPlannedUnits: 'Planned units',
    dashboardActualUnits: 'Actual units',
    dashboardCompletedOrders: 'Completed orders',
    dashboardRemainingOrders: 'Remaining orders',
    dashboardOrderStatus: 'Production order status',
    dashboardProcessRate: 'Process utilization',
    dashboardPlanVsActual: 'Plan vs. actual by line',
    dashboardProductionTrend: 'Hourly production trend',
    dashboardLineOne: 'Line 1',
    dashboardLineTwo: 'Line 2',
    dashboardLineThree: 'Line 3',
    dashboardLineFour: 'Line 4',
    financeAXDescription: 'Connect financial data and AI to improve the speed and accuracy of lending, customer service, and risk operations.',
    productionAXDescription: 'Analyze production data to optimize planning, quality, and equipment operations.',
    semiconductorAXDescription: 'Use precise process data and AI to improve yield and manufacturing efficiency.',
    pharmaAXDescription: 'Connect research, quality, and production data to improve efficiency and traceability.',
    productionDefinitionDescription: 'Connect equipment, process, line, and factory data with AI and digital twins to build autonomous manufacturing systems that can perceive, decide, and act.',
    productionServicesTitle: '2. Production AX services',
    productionServicesDescription: 'Data-driven support for production planning, process monitoring, quality analysis, and equipment operations helps teams make and execute better decisions.',
    productionPlanTitle: '2.1 Production scheduling plan service',
    productionPlanDescription: 'Create executable production plans and schedules by considering demand, materials, equipment availability, and capacity together.',
    productionLogisticsTitle: '2.2 Production logistics system',
    productionLogisticsDescription: 'Connect material and product movement, inventory, and supply flows to coordinate shop-floor logistics and reduce waiting and delays.',
    productionDataStandardizationTitle: '3. Manufacturing data standardization',
    productionDataStandardizationDescription: 'Standardize data from different equipment and systems by aligning its meaning and relationships, creating a reliable foundation for analytics and AI.',
    semanticTitle: '3.1 Semantic',
    semanticDescription: 'Add operational context and meaning to equipment tags, process variables, and quality metrics so data can be interpreted consistently.',
    ontologyTitle: '3.2 Ontology',
    ontologyDescription: 'Model core concepts such as equipment, processes, products, and quality—and their relationships—to connect data and enable knowledge inference.',
    aasTitle: '3.3 AAS (Asset Administration Shell) global manufacturing standardization',
    aasDescription: 'AAS is an industrial standard for digitally representing assets such as equipment and products in a structured format. It organizes identity, technical data, documents, and relationships into defined submodels to support information exchange and interoperability across suppliers, factories, and systems.',
    manufacturingDescription: 'Use orders and machine data to adjust production schedules and trace quality issues.',
    financeDescription: 'Spot unusual payment patterns and find the policies behind financial decisions.',
    semiconductorDescription: 'Compare wafer measurements with tool histories to trace process variation.',
    pharmaDescription: 'Link inspection images to manufacturing records so teams can trace quality decisions.',
    technology: 'Technology Insights',
    resources: 'Resources',
    latestNews: 'News',
    events: 'Events',
    companyOverview: 'Company Overview',
    contact: 'Contact',
    technologyDescription: 'Explore how AI research works, from weather observation to robotics.',
    resourcesDescription: 'Browse guides, reports, and materials for adopting and operating AX solutions.',
    latestNewsDescription: 'Browse AX Solution disclosures.',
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
  chatMessages.value?.lastElementChild?.scrollIntoView({ block: 'start' })
}

async function openChat() {
  chatOpen.value = true
  await nextTick()
  input.value?.focus()
  if (messages.value.length) scrollToLatest()
}

async function closeChat() {
  chatOpen.value = false
  await nextTick()
  chatTrigger.value?.focus({ preventScroll: true })
}

async function selectQuestion(question) {
  const draft = message.value.trimEnd()
  message.value = draft && !t('chatQuestions').includes(draft) ? `${draft}\n${question}` : question
  await nextTick()
  input.value?.focus()
}

function onChatEnter(event) {
  if (event.isComposing) return
  event.preventDefault()
  sendMessage()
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
    <header
      class="site-header"
      :class="{ 'site-header-light': currentPage?.dashboard, 'site-header-dark': ['companyOverview', 'latestNews', 'events'].includes(route.name) }"
    >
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
          :data-industry="currentSlide.id"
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
          <button
            ref="chatTrigger"
            class="hero-link"
            type="button"
            aria-haspopup="dialog"
            :aria-expanded="chatOpen"
            @click="openChat"
          >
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

    <main v-else-if="route.name === 'solutions'" class="content-page solutions-page">
      <div class="page-content">
        <nav class="page-breadcrumb" :aria-label="t('menuNavigation')">
          <RouterLink to="/"><span aria-hidden="true">← </span>{{ t('home') }}</RouterLink>
        </nav>
        <h1 class="page-title">{{ t(currentPage.title) }}</h1>
        <div class="page-subsections">
          <RouterLink
            v-for="key in solutionLinks" :key="key"
            class="solution-link" :to="{ name: key }"
          >
            <img :src="menuPages[key].hero.image" alt="">
            <h2>{{ t(menuPages[key].title) }} <span aria-hidden="true">→</span></h2>
            <p>{{ t(menuPages[key].description) }}</p>
          </RouterLink>
        </div>
      </div>
    </main>

    <main v-else-if="route.name === 'financeAX'" class="production-page production-overview-page">
      <FinanceAX
        :language="language"
        :solution-links="solutionLinks"
        :menu-labels="text[language]"
        @home="navigateHome"
      />
    </main>

    <main v-else-if="currentPage && currentPage.dashboard" class="production-dashboard-page">
      <div class="production-dashboard">
        <nav class="dashboard-breadcrumb" :aria-label="t('menuNavigation')">
          <a href="/" @click.prevent="navigateHome">{{ t('home') }}</a>
          <span aria-hidden="true">/</span>
          <a
            :href="menuPages.productionAX.path"
            @click.prevent="navigateToPage('productionAX')"
          >
            {{ t('productionAX') }}
          </a>
          <span aria-hidden="true">/</span>
          <span>{{ t(currentPage.title) }}</span>
        </nav>

        <header class="dashboard-heading">
          <div>
            <p class="dashboard-kicker">{{ t('productionAX') }}</p>
            <h1>{{ t(currentPage.title) }}</h1>
            <p class="dashboard-description">{{ t(currentPage.description) }}</p>
          </div>
        </header>

        <ProductionSchedulerWorkspace :language="language" />
      </div>
    </main>

    <main v-else-if="currentPage && currentPage.logisticsDashboard" class="production-dashboard-page">
      <div class="production-dashboard">
        <nav class="dashboard-breadcrumb" :aria-label="t('menuNavigation')">
          <a href="/" @click.prevent="navigateHome">{{ t('home') }}</a>
          <span aria-hidden="true">/</span>
          <a :href="menuPages.productionAX.path" @click.prevent="navigateToPage('productionAX')">
            {{ t('productionAX') }}
          </a>
          <span aria-hidden="true">/</span>
          <span>{{ t(currentPage.title) }}</span>
        </nav>

        <header class="dashboard-heading">
          <div>
            <p class="dashboard-kicker">{{ t('productionAX') }}</p>
            <h1>{{ t(currentPage.title) }}</h1>
            <p class="dashboard-description">{{ t(currentPage.description) }}</p>
          </div>
          <div class="dashboard-meta">
            <span class="dashboard-sample-label">{{ t('dashboardSample') }}</span>
            <span class="dashboard-period">{{ t('dashboardToday') }}</span>
          </div>
        </header>

        <ProductionLogisticsWorkspace :language="language" />
      </div>
    </main>

    <main
      v-else-if="currentPage && currentPage.title === 'productionAX'"
      class="production-page production-overview-page"
    >
      <article class="production-overview">
        <nav class="production-overview-breadcrumb" :aria-label="t('menuNavigation')">
          <RouterLink to="/">{{ t('home') }}</RouterLink>
          <span aria-hidden="true">/</span>
          <SolutionMenu :links="solutionLinks" :labels="text[language]" />
        </nav>

        <header class="production-overview-hero">
          <p class="production-overview-kicker">{{ t(currentPage.section) }}</p>
          <h1 class="production-overview-title">{{ t(currentPage.title) }}</h1>
          <p class="production-overview-description">{{ t(currentPage.description) }}</p>
        </header>

        <div class="production-overview-workspace">
          <ProductionAxAssistant :language="language" />
        </div>
      </article>
      <button
        v-if="!chatOpen"
        ref="chatTrigger"
        class="chat-launcher"
        type="button"
        :aria-label="t('talk')"
        aria-haspopup="dialog"
        @click="openChat"
      >
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M5 5.5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-4.5 3v-3H5a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2Z"></path>
          <path d="M8 11h8M8 14h5"></path>
        </svg>
      </button>
    </main>

    <CompanyOverview v-else-if="route.name === 'companyOverview'" :language="language" />

    <DisclosurePage v-else-if="route.name === 'latestNews'" :language="language" />

    <EventsPage v-else-if="route.name === 'events'" :language="language" />

    <IndustryPage
      v-else-if="industry"
      :industry="industry"
      :language="language"
      :labels="text[language]"
    />

    <TechnologyPage
      v-else-if="route.name === 'technology'"
      :language="language"
      :labels="text[language]"
    />

    <main v-else-if="currentPage" class="content-page">
      <article class="page-content">
        <nav class="page-breadcrumb" :aria-label="t('menuNavigation')">
          <RouterLink to="/">{{ t('home') }}</RouterLink>
          <span aria-hidden="true">/</span>
          <SolutionMenu v-if="currentPage.section === 'menuAi'" :links="solutionLinks" :labels="text[language]" />
          <span v-else>{{ t(currentPage.section) }}</span>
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
    </main>

    <main v-else class="content-page">
      <article class="page-content">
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

    <div
      v-if="chatOpen"
      class="chat-widget"
      role="dialog"
      aria-modal="false"
      :aria-label="t('chatTitle')"
      @keydown.esc.stop="closeChat"
    >
      <header class="chat-widget-header">
        <svg class="chat-mark" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M10 3c1.4 6.4 3.6 8.6 10 10-6.4 1.4-8.6 3.6-10 10-1.4-6.4-3.6-8.6-10-10 6.4-1.4 8.6-3.6 10-10ZM19 0c.7 3.2 1.8 4.3 5 5-3.2.7-4.3 1.8-5 5-.7-3.2-1.8-4.3-5-5 3.2-.7 4.3-1.8 5-5Z" />
        </svg>
        <strong>{{ t('chatTitle') }}</strong>
        <button type="button" :aria-label="t('closeChat')" @click="closeChat">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M6 18 18 6" /></svg>
        </button>
      </header>
      <div ref="chatMessages" class="chat-messages" aria-live="polite">
        <div v-if="!messages.length" class="chat-intro">
          <p>{{ t('chatGreeting') }}<strong>{{ t('chatIntro') }}</strong></p>
          <button
            v-for="question in t('chatQuestions')"
            :key="question"
            type="button"
            @click="selectQuestion(question)"
          >
            {{ question }}
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18 18 6M7 6h11v11" /></svg>
          </button>
        </div>
        <div
          v-for="(item, index) in messages"
          :key="index"
          :class="['chat-message', item.role]"
        >
          {{ item.content }}
        </div>
        <p v-if="sending" class="chat-pending">{{ t('chatPending') }}</p>
      </div>
      <form class="chat-form" @submit.prevent="sendMessage">
        <label class="sr-only" for="chat-message">{{ t('messageLabel') }}</label>
        <textarea
          id="chat-message"
          ref="input"
          v-model="message"
          rows="1"
          :placeholder="t('messagePlaceholder')"
          @keydown.enter.exact="onChatEnter"
        ></textarea>
        <button type="submit" :disabled="sending || !message.trim()" :aria-label="t('sendMessage')">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V4m-7 7 7-7 7 7" /></svg>
        </button>
      </form>
    </div>
  </div>
</template>
