<script setup>
import { computed, nextTick, ref } from 'vue'
import DemandForecastDashboard from './DemandForecastDashboard.vue'
import MonthlyProductForecast from './MonthlyProductForecast.vue'
import InventoryProductionAnalysis from './InventoryProductionAnalysis.vue'
import ProductionPerformance from './ProductionPerformance.vue'
import ProductionScheduleAnalysis from './ProductionScheduleAnalysis.vue'

const MAX_CSV_FILE_SIZE = 5 * 1024 * 1024
const MAX_CSV_ROWS = 10000
const MAX_CSV_COLUMNS = 100

const props = defineProps({
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '생산 데이터 분석 및 스케줄링',
    requestTitle: '생산 요청',
    promptPlaceholder: '예: 오늘 17시까지 모터 120개 생산 일정',
    csvUpload: 'CSV 업로드',
    csvRemove: '파일 제거',
    csvFileError: 'CSV 파일을 읽을 수 없습니다. UTF-8 또는 CP949 형식인지 확인해 주세요.',
    csvTooLarge: 'CSV 파일은 5MB 이하만 업로드할 수 있습니다.',
    csvTooManyRows: 'CSV는 최대 10,000행까지 분석할 수 있습니다.',
    csvTooManyColumns: 'CSV는 최대 100개 열까지 분석할 수 있습니다.',
    csvEmpty: '분석할 데이터가 없습니다. 헤더와 데이터 행을 확인해 주세요.',
    csvDashboardTitle: 'CSV 데이터 분석',
    csvLocalNotice: '원본 CSV는 이 브라우저에서 분석합니다. 동의 후 LLM에는 제품별 월별 집계 요약과 추세 예측 값이 전송됩니다.',
    csvCatalogNotice: '이 파일은 제조 AI 데이터셋 목록으로, 생산 실적이 아닌 연도·업종·목적·공정·파일 형식 분포를 보여줍니다. 실제 스케줄링 분석에는 계획량·실적량·설비·시간 정보가 필요합니다.',
    forecastNeedMonth: '월별 수요를 확인할 수 있는 날짜 열 또는 YYYY-MM 형식의 월별 열이 필요합니다.',
    forecastNeedQuantity: '수량·수요·판매·출하 등 실제 수량 열을 찾지 못했습니다.',
    forecastNeedHistory: '예측에는 제품별 최소 6개월의 유효한 월별 실적이 필요합니다.',
    forecastCatalogNotice: '업로드한 데이터셋 카탈로그에는 제품별 월별 수요 실적이 없어 예측값을 생성하지 않았습니다.',
    forecastSummary: '제품별 최근 실적 및 향후 4개월 추세 예측',
    forecastTotalProduct: '전체 수요',
    csvRows: '데이터 행',
    csvColumns: '열 수',
    csvMissing: '결측 셀',
    csvNumeric: '수치형 열',
    csvCategorySection: '범주별 분포',
    csvNumericSection: '수치형 요약',
    csvMin: '최소',
    csvAverage: '평균',
    csvMax: '최대',
    csvCategories: '범주',
    csvNoCharts: '시각화할 범주형 또는 수치형 열이 없습니다.',
    csvAnalyzePrompt: '업로드한 생산 제조 CSV의 요약 통계를 분석하고, 데이터로 뒷받침되는 인사이트를 설명해줘.',
    csvPromptTooLong: 'CSV 요약이 포함된 요청이 너무 깁니다. 입력 프롬프트를 줄여 주세요.',
    csvOther: '기타 범주',
    csvColumnFallback: '열',
    providerNotice: '프롬프트와 대화 내용은 동의 후 설정된 LLM 제공자에게 전송됩니다. CSV를 첨부하면 원본 대신 제품별 월별 집계 요약과 추세 예측 값이 함께 전송됩니다.',
    privacyTitle: '데이터 전송 및 보호 안내',
    privacyDetails: '서버는 이메일·전화번호·자격 증명과 비생산 질문을 차단합니다. 외부 제공자 전송 자체를 완전히 막을 수는 없으므로 민감정보는 입력하지 마세요.',
    consentLabel: '프롬프트와 CSV 집계 요약을 LLM 제공자에게 전송하는 데 동의합니다.',
    promptOrFileRequired: '프롬프트를 입력하거나 CSV 파일을 업로드해 주세요.',
    consentRequired: '분석하려면 LLM 제공자 전송 동의에 체크해 주세요.',
    submit: '분석하기',
    sending: '분석 중...',
    examplesTitle: '분석 바로가기',
    on: '켜짐',
    off: '꺼짐',
    jump: '바로가기',
    examples: [
      { label: '생산 일정', target: 'schedule' },
      { label: '계획 대비 실적', target: 'performance' },
      { label: '품질 분석', target: 'quality' },
      { label: '수요 예측', target: 'forecast' },
      { label: '재고 관리 분석', target: 'inventory' },
    ],
    resultTitle: '생산 분석 결과',
    planReady: '분석 완료',
    needsInformation: '추가 정보 필요',
    summaryTitle: '요약',
    metricsTitle: '핵심 지표',
    scheduleTitle: '스케줄링 결과',
    operation: '공정',
    quantity: '수량',
    equipment: '설비',
    time: '일정',
    note: '비고',
    assumptionsTitle: '전제 조건',
    risksTitle: '위험 및 주의사항',
    questionsTitle: '추가 확인',
    configurationError: 'AI 연결이 설정되지 않았습니다. 서버의 OpenAI API 키와 모델 설정을 확인해 주세요.',
    providerError: 'LLM 분석 요청에 실패했습니다.',
    requestError: '요청에 실패했습니다. 백엔드 서버와 LLM 설정을 확인해 주세요.',
    serverError: '분석 서버에 연결할 수 없습니다. Django 서버가 8000번 포트에서 실행 중인지 확인해 주세요.',
    csrfError: '요청 인증 쿠키를 받지 못했습니다. 이 사이트의 쿠키 허용 여부를 확인해 주세요.',
    responseError: '서버 응답을 읽을 수 없습니다.',
    invalidResponse: '분석 결과 형식이 올바르지 않습니다.',
  },
  en: {
    title: 'Production data analysis and scheduling',
    requestTitle: 'Production request',
    promptPlaceholder: 'Example: Schedule production of 120 motors by 5 PM today',
    csvUpload: 'Upload CSV',
    csvRemove: 'Remove file',
    csvFileError: 'Could not read the CSV. Check that it is UTF-8 or CP949 encoded.',
    csvTooLarge: 'CSV files must be 5 MB or smaller.',
    csvTooManyRows: 'A maximum of 10,000 CSV rows can be analyzed.',
    csvTooManyColumns: 'A maximum of 100 CSV columns can be analyzed.',
    csvEmpty: 'No data to analyze. Check that the file has a header and data rows.',
    csvDashboardTitle: 'CSV data analysis',
    csvLocalNotice: 'The source CSV is analyzed in this browser. After consent, product-level monthly summaries and trend estimates are sent to the LLM.',
    csvCatalogNotice: 'This is a manufacturing AI dataset catalog, not production output data. Charts show year, industry, purpose, process, and file type. Scheduling analysis requires plan, actual, equipment, and time fields.',
    forecastNeedMonth: 'A date column or YYYY-MM monthly columns are required to identify demand by month.',
    forecastNeedQuantity: 'No quantity, demand, sales, or shipment column was found.',
    forecastNeedHistory: 'At least six valid months of actuals are required for each forecasted product.',
    forecastCatalogNotice: 'This dataset catalog has no monthly product demand actuals, so no forecasts were generated.',
    forecastSummary: 'Recent actuals and four-month trend estimates by product',
    forecastTotalProduct: 'Total demand',
    csvRows: 'Data rows',
    csvColumns: 'Columns',
    csvMissing: 'Missing cells',
    csvNumeric: 'Numeric columns',
    csvCategorySection: 'Category distributions',
    csvNumericSection: 'Numeric summary',
    csvMin: 'Min',
    csvAverage: 'Average',
    csvMax: 'Max',
    csvCategories: 'categories',
    csvNoCharts: 'No categorical or numeric columns are available to visualize.',
    csvAnalyzePrompt: 'Analyze the summary statistics of the uploaded production CSV and explain data-supported insights.',
    csvPromptTooLong: 'The request with the CSV summary is too long. Shorten the prompt.',
    csvOther: 'Other categories',
    csvColumnFallback: 'Column',
    providerNotice: 'Your prompt and conversation are sent to the configured LLM provider after consent. If a CSV is attached, product-level monthly summaries and trend estimates are sent instead of the source file.',
    privacyTitle: 'Data sharing and privacy',
    privacyDetails: 'The server blocks emails, phone numbers, credentials, and unrelated questions. Sending to an external provider cannot be fully prevented, so do not enter sensitive data.',
    consentLabel: 'I consent to sending my prompt and CSV summaries to the configured LLM provider.',
    promptOrFileRequired: 'Enter a prompt or upload a CSV file before analyzing.',
    consentRequired: 'Please consent to sending data to the LLM provider before analyzing.',
    submit: 'Analyze',
    sending: 'Analyzing...',
    examplesTitle: 'Dashboards',
    on: 'On',
    off: 'Off',
    jump: 'Go to',
    examples: [
      { label: 'Production schedule', target: 'schedule' },
      { label: 'Plan vs. actual', target: 'performance' },
      { label: 'Quality analysis', target: 'quality' },
      { label: 'Demand forecast', target: 'forecast' },
      { label: 'Inventory analysis', target: 'inventory' },
    ],
    resultTitle: 'Production analysis',
    planReady: 'Analysis complete',
    needsInformation: 'More information needed',
    summaryTitle: 'Summary',
    metricsTitle: 'Key metrics',
    scheduleTitle: 'Scheduling results',
    operation: 'Operation',
    quantity: 'Quantity',
    equipment: 'Equipment',
    time: 'Timing',
    note: 'Notes',
    assumptionsTitle: 'Assumptions',
    risksTitle: 'Risks and checks',
    questionsTitle: 'Follow-up questions',
    configurationError: 'Check the backend LLM configuration and API key.',
    providerError: 'The LLM analysis request failed.',
    requestError: 'The request failed. Check the backend server and LLM configuration.',
    serverError: 'Cannot reach the analysis server. Check that Django is running on port 8000.',
    csrfError: 'Could not initialize the authentication cookie. Check cookie permissions for this site.',
    responseError: 'The server response could not be read.',
    invalidResponse: 'The analysis response has an invalid format.',
  },
}

const copy = computed(() => copyByLanguage[props.language] || copyByLanguage.ko)
const prompt = ref('')
const consentConfirmed = ref(false)
const sending = ref(false)
const errorMessage = ref('')
const conversation = ref([])
const analysis = ref(null)
const csvFileInput = ref(null)
const csvAnalysis = ref(null)
const csvError = ref('')
const panelOverrides = ref({})
const forecastRequested = ref(false)
const showExamples = computed(() => !analysis.value && !csvAnalysis.value)

function panelEnabled(target) {
  const defaultVisible = showExamples.value || (target === 'forecast'
    && (forecastRequested.value || Boolean(csvAnalysis.value?.forecastProducts.length)))
  return panelOverrides.value[target] ?? defaultVisible
}

// Panels render in this order; a panel the user turns on moves to the bottom.
const panelOrder = ref(['forecast', 'schedule', 'performance', 'quality', 'inventory'])

function showPanel(target) {
  panelOverrides.value[target] = true
  panelOrder.value = [...panelOrder.value.filter((key) => key !== target), target]
}

function togglePanel(target) {
  if (panelEnabled(target)) panelOverrides.value[target] = false
  else showPanel(target)
}

async function openPanel(target) {
  if (!panelEnabled(target)) showPanel(target)
  await nextTick()
  const panel = document.getElementById(`ax-${target}`)
  panel?.focus({ preventScroll: true })
  panel?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
}

function decodeCsv(buffer) {
  const bytes = new Uint8Array(buffer)
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes).replace(/^\uFEFF/, '')
  } catch {
    try {
      return new TextDecoder('euc-kr', { fatal: true }).decode(bytes).replace(/^\uFEFF/, '')
    } catch {
      throw new Error(copy.value.csvFileError)
    }
  }
}

function parseCsv(text) {
  const records = []
  let record = []
  let field = ''
  let quoted = false

  for (let index = 0; index < text.length; index += 1) {
    const character = text[index]
    if (quoted) {
      if (character === '"') {
        if (text[index + 1] === '"') {
          field += '"'
          index += 1
        } else {
          quoted = false
        }
      } else {
        field += character
      }
    } else if (character === '"' && field.length === 0) {
      quoted = true
    } else if (character === ',') {
      record.push(field)
      field = ''
    } else if (character === '\r' || character === '\n') {
      record.push(field)
      if (record.some((value) => value.trim())) records.push(record)
      if (records.length > MAX_CSV_ROWS + 1) throw new Error(copy.value.csvTooManyRows)
      record = []
      field = ''
      if (character === '\r' && text[index + 1] === '\n') index += 1
    } else {
      field += character
    }
  }

  if (quoted) throw new Error(copy.value.csvFileError)
  if (field.length || record.length) {
    record.push(field)
    if (record.some((value) => value.trim())) records.push(record)
  }
  if (records.length < 2) throw new Error(copy.value.csvEmpty)

  const originalHeaders = records.shift()
  if (originalHeaders.length > MAX_CSV_COLUMNS) throw new Error(copy.value.csvTooManyColumns)
  const headerCounts = new Map()
  const headers = originalHeaders.map((header, index) => {
    const name = header.trim() || `${copy.value.csvColumnFallback} ${index + 1}`
    const count = headerCounts.get(name) || 0
    headerCounts.set(name, count + 1)
    return count ? `${name} (${count + 1})` : name
  })
  if (records.some((values) => values.length > headers.length)) {
    throw new Error(copy.value.csvFileError)
  }
  const rows = records.map((values) => (
    headers.map((_, index) => (values[index] || '').trim())
  ))
  if (rows.length > MAX_CSV_ROWS) throw new Error(copy.value.csvTooManyRows)
  if (!rows.length) throw new Error(copy.value.csvEmpty)
  return { headers, rows }
}

function parseNumeric(value) {
  const normalized = value.trim().replace(/,/g, '').replace(/%$/, '')
  if (!/^[+-]?(?:\d+\.?\d*|\.\d+)$/.test(normalized)) return null
  const number = Number(normalized)
  return Number.isFinite(number) ? number : null
}

function parseMonthIndex(value) {
  const normalized = String(value).trim()
  const match = normalized.match(
    /^(\d{4})[-/.](0?[1-9]|1[0-2])(?:[-/.]\d{1,2})?(?:[T\s].*)?$/,
  ) || normalized.match(/^(\d{4})\s*년\s*(0?[1-9]|1[0-2])\s*월$/)
    || normalized.match(/^(\d{4})(0[1-9]|1[0-2])$/)
  if (!match) return null
  return Number(match[1]) * 12 + Number(match[2]) - 1
}

function formatMonthIndex(monthIndex) {
  const year = Math.floor(monthIndex / 12)
  const month = (monthIndex % 12) + 1
  return `${year}-${String(month).padStart(2, '0')}`
}

function buildDemandForecast(headers, rows) {
  const totalDemandLabel = copy.value.forecastTotalProduct
  const productColumn = headers.findIndex(
    (header) => /제품|품목|상품|모델|품번|sku|product|item/i.test(header),
  )
  const monthlyColumns = headers
    .map((header, index) => ({ index, monthIndex: parseMonthIndex(header) }))
    .filter((column) => column.monthIndex !== null)
  const groups = new Map()
  const addValue = (name, monthIndex, value) => {
    if (value === null) return
    const key = name || totalDemandLabel
    if (!groups.has(key)) groups.set(key, new Map())
    const series = groups.get(key)
    series.set(monthIndex, (series.get(monthIndex) || 0) + value)
  }

  if (monthlyColumns.length) {
    rows.forEach((row) => {
      const name = productColumn >= 0 ? row[productColumn] : totalDemandLabel
      monthlyColumns.forEach(({ index, monthIndex }) => {
        addValue(name, monthIndex, parseNumeric(row[index]))
      })
    })
  } else {
    const dateColumn = headers.findIndex(
      (header) => /일자|날짜|일시|기준월|연월|월|date|month|period/i.test(header),
    )
    if (dateColumn < 0) {
      return { products: [], reason: copy.value.forecastNeedMonth }
    }

    const demandColumn = headers.findIndex(
      (header) => /수요|demand/i.test(header) && !isIdentifierColumn(header) && !/예측|forecast/i.test(header),
    )
    const quantityColumn = demandColumn >= 0 ? demandColumn : headers.findIndex(
      (header) => /수량|수요|판매|주문|출하|생산량|실적|quantity|demand|sales|orders|shipment|output/i.test(header)
        && !isIdentifierColumn(header),
    )
    if (quantityColumn < 0) {
      return { products: [], reason: copy.value.forecastNeedQuantity }
    }

    rows.forEach((row) => {
      const monthIndex = parseMonthIndex(row[dateColumn])
      if (monthIndex === null) return
      const name = productColumn >= 0 ? row[productColumn] : totalDemandLabel
      addValue(name, monthIndex, parseNumeric(row[quantityColumn]))
    })
  }

  const seriesByProduct = [...groups.entries()].map(([name, series]) => ({
    name,
    points: [...series.entries()]
      .map(([monthIndex, value]) => ({ monthIndex, value }))
      .sort((left, right) => left.monthIndex - right.monthIndex),
  }))
  const eligibleSeries = seriesByProduct.filter((product) => product.points.length >= 6)
  const latestMonth = Math.max(
    -Infinity,
    ...eligibleSeries.map((product) => product.points[product.points.length - 1].monthIndex),
  )
  if (!Number.isFinite(latestMonth)) {
    return { products: [], reason: copy.value.forecastNeedHistory }
  }

  const products = seriesByProduct
    .filter((product) => (
      product.points.length >= 6
      && product.points[product.points.length - 1].monthIndex === latestMonth
    ))
    .map((product) => {
      const points = product.points.slice(-12)
      const firstMonth = points[0].monthIndex
      const coordinates = points.map((point) => point.monthIndex - firstMonth)
      const meanX = coordinates.reduce((sum, value) => sum + value, 0) / coordinates.length
      const meanY = points.reduce((sum, point) => sum + point.value, 0) / points.length
      const varianceX = coordinates.reduce((sum, value) => sum + ((value - meanX) ** 2), 0)
      const covariance = points.reduce(
        (sum, point, index) => sum + ((coordinates[index] - meanX) * (point.value - meanY)),
        0,
      )
      const slope = varianceX ? covariance / varianceX : 0
      const intercept = meanY - slope * meanX
      const rootMeanSquareError = Math.sqrt(points.reduce((sum, point, index) => (
        sum + ((point.value - (intercept + slope * coordinates[index])) ** 2)
      ), 0) / points.length)
      const lastMonth = product.points[product.points.length - 1].monthIndex
      const forecast = Array.from({ length: 4 }, (_, index) => {
        const horizon = index + 1
        const predicted = Math.max(0, intercept + slope * (lastMonth + horizon - firstMonth))
        const margin = 1.28 * rootMeanSquareError * Math.sqrt(horizon)
        return {
          monthIndex: lastMonth + horizon,
          month: formatMonthIndex(lastMonth + horizon),
          value: Math.round(predicted),
          low: Math.max(0, Math.round(predicted - margin)),
          high: Math.max(0, Math.round(predicted + margin)),
        }
      })
      const history = product.points
        .filter((point) => point.monthIndex >= latestMonth - 11)
        .map((point) => ({
          ...point,
          month: formatMonthIndex(point.monthIndex),
        }))

      return {
        name: product.name,
        history,
        forecast,
        totalForecast: forecast.reduce((sum, point) => sum + point.value, 0),
      }
    })
    .sort((left, right) => right.totalForecast - left.totalForecast)
    .slice(0, 30)

  return {
    products,
    reason: products.length ? '' : copy.value.forecastNeedHistory,
  }
}

function isIdentifierColumn(header) {
  return /연번|순번|번호|(?:^|[\s_-])(?:id|no|index|seq)(?:$|[\s_-])/i.test(header)
}

function formatNumber(value) {
  return new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 2,
  }).format(value)
}

function formatPercent(value) {
  return `${new Intl.NumberFormat(props.language === 'en' ? 'en-US' : 'ko-KR', {
    maximumFractionDigits: 1,
  }).format(value)}%`
}

function buildCategoricalChart(header, values, rowCount) {
  const counts = new Map()
  for (const value of values) counts.set(value, (counts.get(value) || 0) + 1)
  const sorted = [...counts.entries()]
    .sort((left, right) => {
      if (/year|년도|연도/i.test(header)) return Number(left[0]) - Number(right[0])
      return right[1] - left[1] || left[0].localeCompare(right[0])
    })
  const visible = sorted.slice(0, 6).map(([label, count]) => ({ label, count }))
  const remainder = sorted.slice(6).reduce((sum, [, count]) => sum + count, 0)
  if (remainder) visible.push({ label: copy.value.csvOther, count: remainder })
  const maxCount = Math.max(...visible.map((item) => item.count))
  return {
    header,
    categoryCount: counts.size,
    values: visible.map((item) => ({
      ...item,
      barWidth: (item.count / maxCount) * 100,
      share: (item.count / rowCount) * 100,
    })),
  }
}

function buildNumericChart(header, values) {
  const numbers = values.map(parseNumeric).filter((value) => value !== null)
  const min = Math.min(...numbers)
  const max = Math.max(...numbers)
  const binCount = Math.min(6, Math.max(3, Math.ceil(Math.sqrt(numbers.length))))
  const step = (max - min) / binCount
  const bins = Array.from({ length: binCount }, (_, index) => {
    const start = min + step * index
    const end = index === binCount - 1 ? max : min + step * (index + 1)
    return {
      label: `${formatNumber(start)}–${formatNumber(end)}`,
      count: 0,
    }
  })
  for (const number of numbers) {
    const binIndex = Math.min(binCount - 1, Math.floor((number - min) / step))
    bins[binIndex].count += 1
  }
  const maxCount = Math.max(...bins.map((item) => item.count))
  return {
    header,
    categoryCount: binCount,
    values: bins.map((item) => ({
      ...item,
      barWidth: (item.count / maxCount) * 100,
      share: (item.count / numbers.length) * 100,
    })),
  }
}

function analyzeCsv(fileName, headers, rows) {
  const cellCount = headers.length * rows.length
  const missingCells = rows.reduce(
    (total, row) => total + row.filter((value) => !value).length,
    0,
  )
  const numericSummaries = []
  const charts = []

  headers.forEach((header, columnIndex) => {
    const values = rows.map((row) => row[columnIndex]).filter(Boolean)
    const distinctCount = new Set(values).size
    const identifier = isIdentifierColumn(header)
    const yearColumn = /year|년도|연도/i.test(header)
    const temporal = yearColumn || /date|일자|날짜|time|시간/i.test(header)
    const monthColumn = parseMonthIndex(header) !== null
    const excludedCategory = /내용|설명|명$|(?:^|\b)(?:name|description|url|link|text)(?:\b|$)|링크|주소/i.test(header)
    const supportsCategory = /year|년도|연도|업종|industry|목적|purpose|공정|process|유형|type|사용조건|category|status|상태|라인|설비|품질|불량|제품|product/i.test(header)
    const numericValues = values.map(parseNumeric).filter((value) => value !== null)
    const numericColumn = values.length > 0 && numericValues.length >= values.length * 0.9

    if (
      !identifier
      && !monthColumn
      && !temporal
      && values.length >= rows.length * 0.7
      && numericValues.length >= 2
      && new Set(numericValues).size > 1
    ) {
      const sorted = [...numericValues].sort((left, right) => left - right)
      numericSummaries.push({
        header,
        min: sorted[0],
        average: numericValues.reduce((sum, value) => sum + value, 0) / numericValues.length,
        max: sorted[sorted.length - 1],
        count: numericValues.length,
      })
      if (new Set(numericValues).size >= 5) charts.push(buildNumericChart(header, values))
    }

    if (
      !identifier
      && !monthColumn
      && (!temporal || yearColumn)
      && !excludedCategory
      && distinctCount > 1
      && distinctCount < rows.length
      && (distinctCount <= 12 || supportsCategory)
      && (!numericColumn || supportsCategory)
    ) {
      charts.push(buildCategoricalChart(header, values, rows.length))
    }
  })

  const normalizedHeaders = headers.map((header) => header.replace(/\s+/g, '').toLocaleLowerCase())
  const isDatasetCatalog = ['기준년도', '업종', '목적', '적용공정']
    .every((field) => normalizedHeaders.some((header) => header.includes(field)))
  const demandForecast = isDatasetCatalog ? { products: [] } : buildDemandForecast(headers, rows)
  const report = {
    fileName,
    rowCount: rows.length,
    columnCount: headers.length,
    missingCells,
    completeness: cellCount ? ((cellCount - missingCells) / cellCount) * 100 : 0,
    numericSummaries,
    charts,
    isDatasetCatalog,
    forecastProducts: demandForecast.products,
    forecastReason: isDatasetCatalog
      ? copy.value.forecastCatalogNotice
      : demandForecast.reason,
  }
  report.llmSummary = buildCsvLlmSummary(report)
  return report
}

function buildCsvLlmSummary(report) {
  const distributions = report.charts.slice(0, 4).map((chart) => (
    `${chart.header}: ${chart.values.slice(0, 4).map(({ label, count }) => `${label} ${count}`).join(', ')}`
  ))
  const numeric = report.numericSummaries.slice(0, 4).map((item) => (
    `${item.header} min ${formatNumber(item.min)}, avg ${formatNumber(item.average)}, max ${formatNumber(item.max)}`
  ))
  const forecast = report.forecastProducts.slice(0, 3).map((product) => {
    const history = product.history.slice(-3)
      .map((point) => `${point.month} ${formatNumber(point.value)}`)
      .join(', ')
    const projected = product.forecast
      .map((point) => `${point.month} ${formatNumber(point.value)}`)
      .join(', ')
    return `${product.name}: actual ${history}; trend estimate ${projected}`
  })
  return [
    `${copy.value.csvRows}: ${report.rowCount}, ${copy.value.csvColumns}: ${report.columnCount}, ${copy.value.csvMissing}: ${report.missingCells}.`,
    forecast.length ? `${copy.value.forecastSummary}: ${forecast.join('; ')}.` : '',
    distributions.length ? `${copy.value.csvCategorySection}: ${distributions.join('; ')}.` : '',
    numeric.length ? `${copy.value.csvNumericSection}: ${numeric.join('; ')}.` : '',
  ].filter(Boolean).join(' ').slice(0, 1250)
}

function getCookie(name) {
  const cookie = document.cookie
    .split('; ')
    .find((item) => item.startsWith(`${name}=`))
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
}

function errorText(data) {
  if (!data || typeof data !== 'object') return copy.value.requestError
  if (data.code === 'llm_not_configured') return copy.value.configurationError
  if (data.code === 'llm_provider_error') {
    return `${copy.value.providerError} ${data.error || ''}`.trim()
  }
  if (typeof data.error === 'string') return data.error
  if (data.error && typeof data.error === 'object') {
    const messages = Object.values(data.error).flat(Infinity)
    if (messages.length) return messages.join(' ')
  }
  return copy.value.requestError
}

async function postJson(payload) {
  const csrfResponse = await fetch('/api/csrf/', { cache: 'no-store' })
  if (!csrfResponse.ok || !csrfResponse.headers.get('content-type')?.includes('application/json')) {
    throw new Error(copy.value.serverError)
  }
  const token = getCookie('csrftoken')
  if (!token) throw new Error(copy.value.csrfError)

  const response = await fetch('/api/production/chat/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': token,
    },
    body: JSON.stringify(payload),
  })
  let data
  try {
    data = await response.json()
  } catch (error) {
    if (error instanceof SyntaxError) {
      throw new Error(response.status >= 500 ? copy.value.serverError : copy.value.responseError)
    }
    throw error
  }
  if (!response.ok) throw new Error(errorText(data))
  return data
}

async function handleCsvUpload(event) {
  const file = event.target.files?.[0]
  if (!file) return

  csvError.value = ''
  errorMessage.value = ''
  csvAnalysis.value = null
  analysis.value = null
  forecastRequested.value = false
  conversation.value = []
  try {
    if (file.size > MAX_CSV_FILE_SIZE) throw new Error(copy.value.csvTooLarge)
    const text = decodeCsv(await file.arrayBuffer())
    const { headers, rows } = parseCsv(text)
    csvAnalysis.value = analyzeCsv(file.name, headers, rows)
  } catch (error) {
    csvError.value = error instanceof Error ? error.message : copy.value.csvFileError
  } finally {
    if (csvFileInput.value) csvFileInput.value.value = ''
  }
}

function removeCsv() {
  csvAnalysis.value = null
  csvError.value = ''
  analysis.value = null
  forecastRequested.value = false
  conversation.value = []
  if (csvFileInput.value) csvFileInput.value.value = ''
}

async function analyzeProduction() {
  const promptText = prompt.value.trim()
  if (sending.value) return
  errorMessage.value = ''
  if (!promptText && !csvAnalysis.value) {
    errorMessage.value = copy.value.promptOrFileRequired
    return
  }
  if (!consentConfirmed.value) {
    errorMessage.value = copy.value.consentRequired
    return
  }
  const content = csvAnalysis.value
    ? `${promptText || copy.value.csvAnalyzePrompt}\n\n${copy.value.csvDashboardTitle}: ${csvAnalysis.value.llmSummary}`
    : promptText
  if (content.length > 2000) {
    errorMessage.value = copy.value.csvPromptTooLong
    return
  }

  const requestMessages = [
    ...conversation.value,
    { role: 'user', content },
  ].slice(-18)
  sending.value = true
  errorMessage.value = ''
  try {
    const response = await postJson({
      messages: requestMessages.map(({ role, content: messageContent }) => ({
        role,
        content: messageContent,
      })),
      data_sharing_consent: consentConfirmed.value,
      language: props.language,
    })
    if (!response.analysis || typeof response.analysis.summary !== 'string') {
      throw new Error(copy.value.invalidResponse)
    }

    conversation.value = [
      ...requestMessages,
      { role: 'assistant', content: response.answer },
    ].slice(-20)
    analysis.value = response.analysis
    forecastRequested.value = /수요|예측|forecast|demand|sales/i.test(promptText)
    prompt.value = ''
  } catch (error) {
    errorMessage.value = error instanceof TypeError ? copy.value.serverError : error.message || copy.value.requestError
  } finally {
    sending.value = false
  }
}
</script>

<template>
  <section class="production-ax-assistant" :aria-label="copy.title">
    <div class="production-ax-assistant-layout" :class="{ 'has-analysis': analysis }">
      <section class="production-ax-request">
        <form @submit.prevent="analyzeProduction">
          <label class="sr-only" for="production-ax-prompt">{{ copy.requestTitle }}</label>
          <div class="production-ax-search-row">
            <input
              id="production-ax-prompt"
              v-model="prompt"
              type="text"
              maxlength="1800"
              autocomplete="off"
              :placeholder="copy.promptPlaceholder"
            >
            <label class="production-ax-upload">
              <span>{{ copy.csvUpload }}</span>
              <input
                ref="csvFileInput"
                type="file"
                accept=".csv,text/csv"
                @change="handleCsvUpload"
              >
            </label>
            <button
              type="submit"
              :disabled="sending"
            >
              {{ sending ? copy.sending : copy.submit }}<span v-if="!sending" aria-hidden="true">↗</span>
            </button>
          </div>
          <div class="production-ax-examples">
            <span>{{ copy.examplesTitle }}</span>
            <div
              v-for="example in copy.examples"
              :key="example.target"
              class="panel-shortcut"
              :class="{ enabled: panelEnabled(example.target) }"
            >
              <button type="button" class="panel-switch" role="switch"
                :aria-checked="panelEnabled(example.target)" :aria-controls="`ax-${example.target}`"
                :title="panelEnabled(example.target) ? copy.on : copy.off"
                @click="togglePanel(example.target)">
                <span aria-hidden="true"></span>{{ example.label }}
              </button>
              <button type="button" class="panel-jump" :aria-controls="`ax-${example.target}`"
                :aria-label="`${copy.jump} · ${example.label}`" :title="copy.jump" @click="openPanel(example.target)">
                <svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">
                  <path d="M8 2v11m-5-5 5 5 5-5" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round" />
                </svg>
              </button>
            </div>
          </div>
          <div v-if="csvAnalysis" class="production-ax-file-status">
            <span>{{ csvAnalysis.fileName }} · {{ formatNumber(csvAnalysis.rowCount) }} {{ copy.csvRows }}</span>
            <button type="button" @click="removeCsv">{{ copy.csvRemove }}</button>
          </div>
          <p v-if="csvError" class="production-ax-error" role="alert">{{ csvError }}</p>
          <div class="production-ax-request-footer">
            <label class="production-ax-consent">
              <input v-model="consentConfirmed" type="checkbox">
              <span>{{ copy.consentLabel }}</span>
            </label>
            <details class="production-ax-privacy-details">
              <summary>{{ copy.privacyTitle }}</summary>
              <p>{{ copy.providerNotice }}</p>
              <p>{{ copy.privacyDetails }}</p>
            </details>
          </div>
        </form>
        <p v-if="errorMessage" class="production-ax-error" role="alert">{{ errorMessage }}</p>
      </section>

      <section
        v-if="analysis"
        class="production-ax-analysis"
        :aria-label="copy.resultTitle"
        aria-live="polite"
      >
        <header class="production-ax-analysis-heading">
          <div>
            <p>{{ copy.resultTitle }}</p>
            <h3>{{ copy.summaryTitle }}</h3>
          </div>
          <span :class="{ 'needs-information': analysis.status === 'needs_info' }">
            {{ analysis.status === 'needs_info' ? copy.needsInformation : copy.planReady }}
          </span>
        </header>
        <p class="production-ax-analysis-summary">{{ analysis.summary }}</p>

        <section v-if="analysis.metrics.length" class="production-ax-analysis-section">
          <h4>{{ copy.metricsTitle }}</h4>
          <div class="production-ax-metrics">
            <article v-for="(metric, index) in analysis.metrics" :key="index">
              <span>{{ metric.label }}</span>
              <strong>{{ metric.value }}</strong>
            </article>
          </div>
        </section>

        <section v-if="analysis.steps.length" class="production-ax-analysis-section">
          <h4>{{ copy.scheduleTitle }}</h4>
          <div class="production-ax-schedule">
            <article v-for="(step, index) in analysis.steps" :key="index">
              <header>
                <strong>{{ step.operation }}</strong>
                <span v-if="step.quantity">{{ step.quantity }}</span>
              </header>
              <dl>
                <div v-if="step.equipment">
                  <dt>{{ copy.equipment }}</dt>
                  <dd>{{ step.equipment }}</dd>
                </div>
                <div v-if="step.time">
                  <dt>{{ copy.time }}</dt>
                  <dd>{{ step.time }}</dd>
                </div>
                <div v-if="step.note">
                  <dt>{{ copy.note }}</dt>
                  <dd>{{ step.note }}</dd>
                </div>
              </dl>
            </article>
          </div>
        </section>

        <section
          v-for="section in [
            { title: copy.assumptionsTitle, items: analysis.assumptions },
            { title: copy.risksTitle, items: analysis.risks },
            { title: copy.questionsTitle, items: analysis.questions },
          ]"
          v-show="section.items.length"
          :key="section.title"
          class="production-ax-analysis-section"
        >
          <h4>{{ section.title }}</h4>
          <ul>
            <li v-for="(item, index) in section.items" :key="index">{{ item }}</li>
          </ul>
        </section>
      </section>
    </div>

    <div
      v-for="target in panelOrder"
      v-show="panelEnabled(target)"
      :id="`ax-${target}`"
      :key="target"
      tabindex="-1"
      class="analysis-panel"
    >
      <template v-if="target === 'forecast'">
        <DemandForecastDashboard
          v-if="csvAnalysis"
          :products="csvAnalysis.forecastProducts"
          :unavailable-reason="csvAnalysis.forecastReason"
          :language="language"
        />
        <MonthlyProductForecast v-else :language="language" />
      </template>
      <ProductionScheduleAnalysis v-else-if="target === 'schedule'" :language="language" />
      <ProductionPerformance v-else-if="target === 'performance'" :language="language" />
      <ProductionPerformance v-else-if="target === 'quality'" quality :language="language" />
      <InventoryProductionAnalysis v-else :language="language" />
    </div>

    <section
      v-if="csvAnalysis"
      class="production-ax-csv-report"
      :aria-label="copy.csvDashboardTitle"
      aria-live="polite"
    >
      <header class="production-ax-csv-heading">
        <div>
          <h2>{{ copy.csvDashboardTitle }}</h2>
          <p>{{ csvAnalysis.fileName }}</p>
        </div>
        <span>{{ formatNumber(csvAnalysis.rowCount) }} {{ copy.csvRows }}</span>
      </header>
      <p class="production-ax-csv-notice">{{ copy.csvLocalNotice }}</p>
      <p v-if="csvAnalysis.isDatasetCatalog" class="production-ax-csv-catalog-notice">
        {{ copy.csvCatalogNotice }}
      </p>

      <div class="production-ax-csv-metrics">
        <article>
          <span>{{ copy.csvRows }}</span>
          <strong>{{ formatNumber(csvAnalysis.rowCount) }}</strong>
        </article>
        <article>
          <span>{{ copy.csvColumns }}</span>
          <strong>{{ formatNumber(csvAnalysis.columnCount) }}</strong>
        </article>
        <article>
          <span>{{ copy.csvMissing }}</span>
          <strong>{{ formatNumber(csvAnalysis.missingCells) }}</strong>
        </article>
        <article>
          <span>{{ copy.csvNumeric }}</span>
          <strong>{{ formatNumber(csvAnalysis.numericSummaries.length) }}</strong>
        </article>
      </div>

      <section v-if="csvAnalysis.charts.length" class="production-ax-csv-section">
        <h3>{{ copy.csvCategorySection }}</h3>
        <div class="production-ax-csv-charts">
          <article v-for="chart in csvAnalysis.charts" :key="chart.header">
            <header>
              <h4>{{ chart.header }}</h4>
              <span>{{ formatNumber(chart.categoryCount) }} {{ copy.csvCategories }}</span>
            </header>
            <div class="production-ax-csv-bars">
              <div v-for="item in chart.values" :key="item.label">
                <div class="production-ax-csv-bar-label">
                  <span>{{ item.label }}</span>
                  <strong>{{ formatNumber(item.count) }} · {{ formatPercent(item.share) }}</strong>
                </div>
                <div
                  class="production-ax-csv-bar-track"
                  role="progressbar"
                  :aria-label="`${chart.header}: ${item.label}`"
                  :aria-valuenow="Math.round(item.barWidth)"
                  :aria-valuetext="`${formatNumber(item.count)} ${copy.csvRows}, ${formatPercent(item.share)}`"
                  aria-valuemin="0"
                  aria-valuemax="100"
                >
                  <span :style="{ width: `${item.barWidth}%` }"></span>
                </div>
              </div>
            </div>
          </article>
        </div>
      </section>
      <p v-else class="production-ax-csv-notice">{{ copy.csvNoCharts }}</p>

      <section v-if="csvAnalysis.numericSummaries.length" class="production-ax-csv-section">
        <h3>{{ copy.csvNumericSection }}</h3>
        <div class="production-ax-csv-numeric">
          <article v-for="item in csvAnalysis.numericSummaries" :key="item.header">
            <h4>{{ item.header }}</h4>
            <dl>
              <div><dt>{{ copy.csvMin }}</dt><dd>{{ formatNumber(item.min) }}</dd></div>
              <div><dt>{{ copy.csvAverage }}</dt><dd>{{ formatNumber(item.average) }}</dd></div>
              <div><dt>{{ copy.csvMax }}</dt><dd>{{ formatNumber(item.max) }}</dd></div>
            </dl>
          </article>
        </div>
      </section>
    </section>
  </section>
</template>

<style scoped>
.production-ax-assistant {
  color-scheme: dark;
  --ax-panel: #090a0c;
  --ax-inset: #141619;
  --ax-field: #0c0e10;
  --ax-border: #2c3036;
  --ax-control: #414750;
  --ax-grid: #282d33;
  --ax-track: #242930;
  --ax-text: #f4f6fa;
  --ax-body: #c3cbd6;
  --ax-muted: #a0acbc;
  --ax-accent: #8fbaff;
  --ax-highlight: #192841;
  --ax-good: #62e6b1;
  --ax-good-bg: #0c2b21;
  --ax-bad: #ff919c;
  --ax-bad-bg: #35191e;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  min-width: 0;
}

.analysis-panel {
  min-width: 0;
  scroll-margin-top: 16px;
  border-radius: 12px;
}

.analysis-panel:focus-visible {
  outline: 2px solid #4ade80;
  outline-offset: 2px;
}

.production-ax-analysis-heading h3,
.production-ax-analysis-section h4 {
  margin: 0;
  color: #fff;
}

.production-ax-privacy-details,
.production-ax-consent,
.production-ax-examples,
.production-ax-analysis-summary,
.production-ax-analysis-section ul {
  color: rgba(255, 255, 255, 0.74);
  font-size: 0.88rem;
  line-height: 1.6;
}

.production-ax-analysis-summary {
  margin: 0;
}

.production-ax-assistant-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 24px;
  min-width: 0;
}

.production-ax-assistant-layout.has-analysis {
  grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
  align-items: start;
}

.production-ax-request,
.production-ax-analysis {
  display: grid;
  align-content: start;
  gap: 12px;
  min-width: 0;
}

.production-ax-privacy-details summary {
  width: fit-content;
  color: #4ade80;
  cursor: pointer;
  font-size: 0.82rem;
  font-weight: 600;
}

.production-ax-privacy-details p {
  margin: 8px 0 0;
}

.production-ax-request form {
  display: grid;
  gap: 11px;
}

.production-ax-search-row {
  display: flex;
  gap: 9px;
  min-width: 0;
}

.production-ax-search-row input {
  flex: 1;
  min-width: 0;
  min-height: 42px;
  padding: 9px 11px;
  border: 1px solid rgba(255, 255, 255, 0.38);
  border-radius: 2px;
  background: rgba(13, 17, 22, 0.58);
  color: #fff;
  font: inherit;
}

.production-ax-search-row input::placeholder {
  color: rgba(255, 255, 255, 0.48);
}

.production-ax-search-row input:focus-visible {
  border-color: #22c55e;
  outline: 2px solid rgba(34, 197, 94, 0.3);
  outline-offset: 2px;
}

.production-ax-upload {
  position: relative;
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  min-width: 82px;
  min-height: 42px;
  padding: 0 10px;
  border: 1px solid rgba(255, 255, 255, 0.28);
  border-radius: 2px;
  color: rgba(255, 255, 255, 0.9);
  font-size: 0.78rem;
  cursor: pointer;
}

.production-ax-upload:hover,
.production-ax-upload:focus-within {
  border-color: #22c55e;
  color: #fff;
}

.production-ax-upload input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.production-ax-search-row > button {
  display: inline-flex;
  flex: none;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-width: 90px;
  min-height: 42px;
  padding: 0 13px;
  border: 1px solid #15803d;
  border-radius: 2px;
  background: #15803d;
  color: #fff;
  font: inherit;
  font-size: 0.82rem;
  font-weight: 700;
  cursor: pointer;
}

.production-ax-search-row > button:hover:not(:disabled) {
  border-color: #16a34a;
  background: #16a34a;
}

.production-ax-search-row > button:disabled {
  cursor: not-allowed;
  opacity: 0.52;
}

.production-ax-request-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 14px;
}

.production-ax-consent {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  min-width: 0;
  font-size: 0.78rem;
}

.production-ax-consent input {
  flex: none;
  margin: 4px 0 0;
  accent-color: #22c55e;
}

.production-ax-request-footer .production-ax-privacy-details {
  font-size: 0.76rem;
}

.production-ax-examples {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 7px 5px;
  font-size: 0.75rem;
}

.production-ax-examples > span {
  margin-right: 2px;
}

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
.panel-shortcut button:hover, .panel-shortcut button:focus-visible {
  color: #fff;
  background: #ffffff12;
}

.production-ax-file-status {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: rgba(255, 255, 255, 0.72);
  font-size: 0.78rem;
}

.production-ax-file-status > span {
  min-width: 0;
  overflow-wrap: anywhere;
}

.production-ax-file-status button {
  flex: none;
  padding: 2px 0;
  border: 0;
  background: transparent;
  color: #4ade80;
  font: inherit;
  cursor: pointer;
}

.production-ax-error {
  margin: 0;
  color: #fca5a5;
  font-size: 0.86rem;
}

.production-ax-analysis {
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.035);
  animation: production-analysis-enter 350ms ease-out both;
}

.production-ax-analysis-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.production-ax-analysis-heading > div {
  display: grid;
  gap: 5px;
}

.production-ax-analysis-heading p {
  margin: 0;
  color: #4ade80;
  font-size: 0.75rem;
  font-weight: 700;
}

.production-ax-analysis-heading h3 {
  font-size: 1rem;
}

.production-ax-analysis-heading > span {
  flex: none;
  padding: 4px 8px;
  border-radius: 999px;
  background: rgba(34, 197, 94, 0.16);
  color: #86efac;
  font-size: 0.72rem;
  font-weight: 700;
}

.production-ax-analysis-heading > span.needs-information {
  background: rgba(245, 158, 11, 0.18);
  color: #fcd34d;
}

.production-ax-analysis-summary {
  color: rgba(255, 255, 255, 0.86);
}

.production-ax-analysis-section {
  display: grid;
  gap: 8px;
  min-width: 0;
}

.production-ax-analysis-section h4 {
  font-size: 0.84rem;
}

.production-ax-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
  gap: 8px;
}

.production-ax-metrics article,
.production-ax-schedule article {
  display: grid;
  gap: 6px;
  min-width: 0;
  padding: 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.055);
}

.production-ax-metrics article span {
  color: rgba(255, 255, 255, 0.62);
  font-size: 0.74rem;
  overflow-wrap: anywhere;
}

.production-ax-metrics article strong {
  color: #fff;
  font-size: 0.96rem;
  overflow-wrap: anywhere;
}

.production-ax-schedule {
  display: grid;
  gap: 7px;
}

.production-ax-schedule article > header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  color: #fff;
}

.production-ax-schedule article > header span {
  color: #4ade80;
  font-size: 0.8rem;
  font-weight: 700;
  text-align: right;
}

.production-ax-schedule dl {
  display: grid;
  gap: 5px;
  margin: 0;
}

.production-ax-schedule dl > div {
  display: grid;
  grid-template-columns: minmax(58px, auto) minmax(0, 1fr);
  gap: 8px;
  font-size: 0.78rem;
  line-height: 1.5;
}

.production-ax-schedule dt {
  color: rgba(255, 255, 255, 0.58);
}

.production-ax-schedule dd {
  min-width: 0;
  margin: 0;
  color: rgba(255, 255, 255, 0.88);
  overflow-wrap: anywhere;
}

.production-ax-analysis-section ul {
  display: grid;
  gap: 5px;
  margin: 0;
  padding-left: 18px;
}

.production-ax-csv-report {
  display: grid;
  gap: 15px;
  min-width: 0;
  margin-top: 6px;
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.035);
}

.production-ax-csv-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.production-ax-csv-heading h2 {
  margin: 0;
  color: #fff;
  font-size: 1.05rem;
}

.production-ax-csv-heading p {
  margin: 5px 0 0;
  color: rgba(255, 255, 255, 0.62);
  font-size: 0.76rem;
  overflow-wrap: anywhere;
}

.production-ax-csv-heading > span {
  flex: none;
  color: #4ade80;
  font-size: 0.78rem;
  font-weight: 700;
}

.production-ax-csv-notice,
.production-ax-csv-catalog-notice {
  margin: 0;
  color: rgba(255, 255, 255, 0.7);
  font-size: 0.78rem;
  line-height: 1.55;
}

.production-ax-csv-catalog-notice {
  padding: 10px 12px;
  border-left: 2px solid #f59e0b;
  background: rgba(245, 158, 11, 0.08);
  color: #fcdba0;
}

.production-ax-csv-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(115px, 1fr));
  gap: 8px;
}

.production-ax-csv-metrics article {
  display: grid;
  gap: 5px;
  min-width: 0;
  padding: 10px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.055);
}

.production-ax-csv-metrics article span {
  color: rgba(255, 255, 255, 0.62);
  font-size: 0.72rem;
}

.production-ax-csv-metrics article strong {
  color: #fff;
  font-size: 1rem;
}

.production-ax-csv-section {
  display: grid;
  gap: 9px;
  min-width: 0;
}

.production-ax-csv-section > h3 {
  margin: 0;
  color: #fff;
  font-size: 0.9rem;
}

.production-ax-csv-charts,
.production-ax-csv-numeric {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 9px;
}

.production-ax-csv-charts > article,
.production-ax-csv-numeric > article {
  display: grid;
  align-content: start;
  gap: 10px;
  min-width: 0;
  padding: 12px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.055);
}

.production-ax-csv-charts > article > header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}

.production-ax-csv-charts h4,
.production-ax-csv-numeric h4 {
  min-width: 0;
  margin: 0;
  color: #fff;
  font-size: 0.82rem;
  overflow-wrap: anywhere;
}

.production-ax-csv-charts > article > header span {
  flex: none;
  color: rgba(255, 255, 255, 0.56);
  font-size: 0.7rem;
}

.production-ax-csv-bars {
  display: grid;
  gap: 9px;
}

.production-ax-csv-bars > div {
  display: grid;
  gap: 4px;
  min-width: 0;
}

.production-ax-csv-bar-label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  color: rgba(255, 255, 255, 0.78);
  font-size: 0.72rem;
}

.production-ax-csv-bar-label span {
  min-width: 0;
  overflow-wrap: anywhere;
}

.production-ax-csv-bar-label strong {
  flex: none;
  color: rgba(255, 255, 255, 0.62);
  font-size: 0.68rem;
  font-variant-numeric: tabular-nums;
}

.production-ax-csv-bar-track {
  height: 6px;
  overflow: hidden;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.1);
}

.production-ax-csv-bar-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: #22c55e;
}

.production-ax-csv-numeric h4 {
  margin-bottom: 2px;
}

.production-ax-csv-numeric dl {
  display: grid;
  gap: 6px;
  margin: 0;
}

.production-ax-csv-numeric dl > div {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.75rem;
}

.production-ax-csv-numeric dt {
  color: rgba(255, 255, 255, 0.62);
}

.production-ax-csv-numeric dd {
  margin: 0;
  color: #fff;
  font-variant-numeric: tabular-nums;
}

@keyframes production-analysis-enter {
  from {
    opacity: 0;
    transform: translateX(16px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@media (max-width: 760px) {
  .production-ax-assistant-layout.has-analysis {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 520px) {
  .production-ax-examples {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(148px, 1fr));
    gap: 7px;
  }

  .panel-shortcut .panel-switch { flex: 1; justify-content: flex-start; text-align: left; }
  .panel-switch span { flex: none; }
  .panel-shortcut .panel-jump { width: 30px; }

  .production-ax-request-footer {
    align-items: flex-start;
  }

  .production-ax-upload {
    min-width: 70px;
    padding: 0 7px;
  }

  .production-ax-search-row > button {
    min-width: 74px;
    padding: 0 9px;
  }

  .production-ax-csv-report {
    padding: 12px;
  }

  .production-ax-csv-charts,
  .production-ax-csv-numeric {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (prefers-reduced-motion: reduce) {
  .production-ax-analysis {
    animation: none;
  }
}
</style>
