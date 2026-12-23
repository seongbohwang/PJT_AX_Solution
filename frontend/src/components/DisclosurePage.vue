<script setup>
import { computed, ref } from 'vue'

const props = defineProps({ language: { type: String, required: true } })
const expanded = ref(true)
const selected = ref(null)
const pageSize = 5
const visibleCount = ref(pageSize)

const copy = computed(() => props.language === 'ko' ? {
  heading: '공시정보',
  sample: '예시',
  notice: '아래 공시자료와 안내문은 모두 가상 예시입니다.',
  guide: '공시정보관리규정',
  newTab: '새 창에서 열기',
  date: '제출일자',
  title: '공시제목',
  filer: '제출 의무자',
  more: '더 보기',
  less: '접기',
  source: '실제 공시 조회',
  dart: 'DART 전자공시시스템',
} : {
  heading: 'Disclosures',
  sample: 'Sample',
  notice: 'All filings and the guide are fictional examples.',
  guide: 'Disclosure policy guide (Korean)',
  newTab: 'Opens in a new tab',
  date: 'Filed on',
  title: 'Filing title',
  filer: 'Filed by',
  more: 'Show more',
  less: 'Show less',
  source: 'View official filings',
  dart: 'DART',
})

const samples = [
  {
    date: '2027-08-13',
    ko: ['반기보고서 제출', '2027년 상반기에는 생산 일정 관리와 수요 예측 기능을 통합했습니다. 하반기에는 부품 제조 현장으로 시범 운영을 확대할 계획입니다.'],
    en: ['Half-year report', 'In the first half of 2027, we integrated production scheduling and demand forecasting. We plan to expand the pilot to parts manufacturers in the second half.'],
  },
  {
    date: '2027-07-02',
    ko: ['생산 AX 솔루션 공급계약 체결', '모터 제조 공장 2곳에 생산 계획 및 재고 관리 솔루션을 공급하는 계약을 체결했습니다. 설치와 현장 교육은 10월까지 진행합니다.'],
    en: ['Production AX supply agreement', 'We signed an agreement to supply production planning and inventory management software to two motor plants. Installation and staff training will run through October.'],
  },
  {
    date: '2027-05-14',
    ko: ['1분기보고서 제출', '2027년 1분기에는 생산 라인 3곳에서 품질 분석 기능을 시험했습니다. 공정별 불량률과 생산 실적을 한 화면에서 비교할 수 있도록 개선했습니다.'],
    en: ['First-quarter report', 'In Q1 2027, we tested quality analytics on three production lines and added a view comparing defect rates and output by process.'],
  },
  {
    date: '2027-04-08',
    ko: ['제조 AI 연구설비 투자 결정', '제품 외관 검사 모델을 개발하기 위해 촬영 장비와 시험용 생산 라인을 도입하기로 결정했습니다. 6월부터 장비를 설치할 예정입니다.'],
    en: ['Investment in manufacturing AI research', 'We approved the purchase of imaging equipment and a test line to develop visual inspection models. Installation is scheduled to begin in June.'],
  },
  {
    date: '2027-03-26',
    ko: ['정기주주총회 결과', '3월 26일 정기주주총회에서 제1기 재무제표를 승인하고 올해 사업 계획을 보고했습니다.'],
    en: ['Annual general meeting results', 'At the March 26 meeting, shareholders approved the first financial statements and reviewed the business plan for the year.'],
  },
  {
    date: '2027-03-10',
    ko: ['정기주주총회 소집공고', '3월 26일 오전 10시 본사 회의실에서 정기주주총회를 개최합니다. 주요 안건은 제1기 재무제표 승인입니다.'],
    en: ['Notice of annual general meeting', 'The meeting will take place at headquarters on March 26 at 10 a.m. The main item is approval of the first financial statements.'],
  },
  {
    date: '2027-01-12',
    ko: ['자율제조 실증 사업 참여 결정', '생산 계획을 자동으로 조정하는 기술을 검증하기 위해 2월부터 6개월간 제조 기업과 공동 실증을 진행합니다.'],
    en: ['Autonomous manufacturing pilot', 'In February, we will begin a six-month pilot with a manufacturer to test automatic production schedule adjustments.'],
  },
]

function toggleMore() {
  visibleCount.value = visibleCount.value < samples.length ? samples.length : pageSize
  selected.value = null
}
</script>

<template>
  <main class="disclosures">
    <h1>
      <button type="button" :aria-expanded="expanded" aria-controls="filings" @click="expanded = !expanded">
        {{ copy.heading }}
        <span class="chevron" :class="{ up: !expanded }" aria-hidden="true"></span>
      </button>
    </h1>

    <section v-show="expanded" id="filings" :aria-label="copy.heading">
      <div class="toolbar">
        <p><strong>{{ copy.sample }}</strong>{{ copy.notice }}</p>
        <a class="guide" href="/documents/disclosure-guide-sample.pdf" target="_blank" rel="noopener">
          {{ copy.guide }}
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M2 2h20v14l-6 6H2zM16 22v-6h6" fill="none" stroke="currentColor" />
            <text x="12" y="13" text-anchor="middle" fill="currentColor" font-size="7" font-weight="700">PDF</text>
          </svg>
          <span class="sr-only">{{ copy.sample }} PDF · {{ copy.newTab }}</span>
        </a>
      </div>

      <table>
        <caption class="sr-only">{{ copy.heading }} · {{ copy.sample }}</caption>
        <thead>
          <tr>
            <th scope="col">{{ copy.date }}</th>
            <th scope="col">{{ copy.title }}</th>
            <th scope="col">{{ copy.filer }}</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="item in samples.slice(0, visibleCount)" :key="item.date">
            <tr :class="{ active: selected === item.date }">
              <td><time :datetime="item.date">{{ item.date.replaceAll('-', '.') }}</time></td>
              <td>
                <button
                  type="button" :aria-expanded="selected === item.date" :aria-controls="'detail-' + item.date"
                  @click="selected = selected === item.date ? null : item.date"
                >
                  {{ item[language][0] }}
                  <span class="chevron" :class="{ up: selected === item.date }" aria-hidden="true"></span>
                </button>
              </td>
              <td>AX Solution</td>
            </tr>
            <tr v-show="selected === item.date" :id="'detail-' + item.date" class="detail">
              <td colspan="3"><strong>{{ copy.sample }}</strong>{{ item[language][1] }}</td>
            </tr>
          </template>
        </tbody>
      </table>

      <p class="source">
        {{ copy.source }}
        <a href="https://dart.fss.or.kr/" target="_blank" rel="noopener">
          {{ copy.dart }} <span aria-hidden="true">↗</span>
          <span class="sr-only">{{ copy.newTab }}</span>
        </a>
      </p>
      <button v-if="samples.length > pageSize" class="more" type="button" @click="toggleMore">
        {{ visibleCount < samples.length ? copy.more : copy.less }}
        <span>{{ visibleCount }} / {{ samples.length }}</span>
        <span class="chevron" :class="{ up: visibleCount === samples.length }" aria-hidden="true"></span>
      </button>
    </section>
  </main>
</template>

<style scoped>
.disclosures {
  min-height: 100vh;
  padding: 112px max(24px, (100% - 1200px) / 2) 96px;
  background: #fff;
  color: #10151b;
  font-family: Arial, "Noto Sans KR", "Malgun Gothic", sans-serif;
  letter-spacing: -0.025em;
  word-break: keep-all;
}

h1, p { margin: 0; }
h1 { font-size: 20px; }

button, a {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  border: 0;
  background: transparent;
  color: inherit;
  text-decoration: none;
  letter-spacing: inherit;
}

h1 button, td button {
  width: 100%;
  justify-content: space-between;
  text-align: left;
}

h1 button {
  min-height: 64px;
  padding: 0 24px;
  border-block: 1px solid #e1e4e8;
  border-bottom-color: #1b2027;
}

.chevron {
  flex: none;
  width: 0.6em;
  height: 0.6em;
  margin: -0.25em 0.15em 0;
  border: solid currentColor;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

.chevron.up {
  transform: rotate(225deg);
  margin-top: 0.25em;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
  margin: 56px 0 16px;
}

.toolbar p, .source, .more span {
  font-size: 14px;
  color: #536173;
}

strong {
  display: inline-block;
  padding: 3px 8px;
  margin-right: 9px;
  background: #fff2c8;
  color: #674300;
  font-size: 13px;
  line-height: 1.4;
}

.guide {
  margin-left: auto;
  min-height: 48px;
  padding: 0 16px;
  border: 1px solid #d5d9df;
}

.guide svg { width: 21px; }
.guide:hover { border-color: currentColor; }

table {
  width: 100%;
  table-layout: fixed;
  border-collapse: collapse;
  text-align: center;
}

thead { border-block: 2px solid #202327; }
th { height: 74px; }
th:first-child, th:last-child { width: 18%; }
td { padding: 0 10px; border-bottom: 1px solid #e2e5e9; }
td:first-child, td:last-child { font-size: 15px; color: #485365; }
time { font-variant-numeric: tabular-nums; }
td button { padding: 18px 12px; line-height: 1.6; }
td button .chevron { font-size: 13px; color: #687385; }
tbody tr:hover, tr.active, tr.detail { background: #f7f8fa; }
tr.active td { border-bottom-color: transparent; }
tr.active button { font-weight: 700; }
tr.detail td { padding: 0 12% 24px calc(18% + 22px); text-align: left; line-height: 1.8; }
.source { margin-top: 16px; }
.source a { gap: 4px; margin-left: 6px; color: #284e79; }
.source a:hover, td button:hover { text-decoration: underline; text-underline-offset: 4px; }
.more { display: flex; margin: 40px auto 0; padding: 12px 20px; }
.more:hover { background: #f7f8fa; }

@media (max-width: 680px) {
  .disclosures { padding: 88px 16px 64px; font-size: 14px; }
  h1 { font-size: 18px; }
  h1 button { padding: 0 12px; min-height: 56px; }
  .toolbar { margin-top: 28px; }
  .toolbar p, .source { font-size: 13px; line-height: 1.7; }
  .guide { min-height: 44px; padding: 0 12px; }
  th { height: 54px; font-size: 13px; }
  th:first-child, th:last-child { width: 25%; }
  td { padding: 0 2px; }
  td:first-child, td:last-child { font-size: 12px; }
  td button { padding: 14px 6px; gap: 6px; overflow-wrap: anywhere; }
  tr.detail td { padding: 0 12px 16px; font-size: 14px; }
}
</style>
