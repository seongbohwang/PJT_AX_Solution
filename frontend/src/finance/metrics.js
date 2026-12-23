// 재무 분석 예시: 가상 회사의 4년치 재무제표(단위 억 원)로 다섯 가지 분석 지표를 계산한다. 실제 회사가 아니다.
export const years = ['2022', '2023', '2024', '2025']

export const statements = {
  revenue: [8200, 8660, 9180, 9850], // 매출
  cogs: [5900, 6280, 6560, 7010], // 매출원가
  operating: [520, 610, 740, 820], // 영업이익
  interest: [60, 72, 95, 110], // 이자비용
  net: [310, -80, 450, 560], // 순이익
  assets: [9800, 10400, 11500, 12300], // 자산총계
  current: [4200, 4350, 4700, 5100], // 유동자산
  inventory: [1100, 1250, 1450, 1700], // 재고자산
  receivables: [1300, 1380, 1420, 1500], // 매출채권
  cash: [900, 820, 880, 950], // 현금성자산
  currentLiab: [2600, 2800, 2950, 3100], // 유동부채
  payables: [800, 850, 880, 920], // 매입채무
  liabilities: [4900, 5400, 6200, 6400], // 부채총계
  equity: [4900, 5000, 5300, 5900], // 자본총계
  borrowings: [2200, 2600, 3300, 3200], // 차입금
  cfo: [780, 540, 910, 1050], // 영업활동 현금흐름
  cfi: [-650, -900, -1300, -700], // 투자활동 현금흐름
  cff: [-80, 280, 450, -250], // 재무활동 현금흐름
  capex: [600, 820, 1200, 650], // 설비투자
}
const s = statements

// 숫자 + 단위(소수 한 자리까지)
export const fmt = (value, unit = '') => `${Number(value).toLocaleString('ko-KR', { maximumFractionDigits: 1 })}${unit}`

const each = (f) => years.map((_, i) => Math.round(f(i) * 10) / 10)
const pct = (a, b) => each((i) => (a[i] / b[i]) * 100)
const times = (a, b) => each((i) => a[i] / b[i])
const days = (a, b) => each((i) => (a[i] / b[i]) * 365)

const dio = days(s.inventory, s.cogs) // 재고 보유 일수
const dso = days(s.receivables, s.revenue) // 매출채권 회수 일수
const dpo = days(s.payables, s.cogs) // 매입채무 지급 일수

// 지표마다 [이름, 값, 단위, 높을수록 좋은가]
const metric = (label, values, unit, higherIsBetter) => ({ label, values, unit, higherIsBetter })

export const analyses = [
  {
    key: 'liquidity',
    metrics: [
      metric('유동비율', pct(s.current, s.currentLiab), '%', true),
      metric('당좌비율', each((i) => ((s.current[i] - s.inventory[i]) / s.currentLiab[i]) * 100), '%', true),
      metric('순운전자본', each((i) => s.current[i] - s.currentLiab[i]), '억', true),
      metric('현금전환주기', each((i) => dio[i] + dso[i] - dpo[i]), '일', false),
    ],
  },
  {
    key: 'profitability',
    metrics: [
      metric('영업이익률', pct(s.operating, s.revenue), '%', true),
      metric('순이익률', pct(s.net, s.revenue), '%', true),
      metric('ROA', pct(s.net, s.assets), '%', true),
      metric('ROE', pct(s.net, s.equity), '%', true),
    ],
  },
  {
    key: 'leverage',
    metrics: [
      metric('부채비율', pct(s.liabilities, s.equity), '%', false),
      metric('차입금의존도', pct(s.borrowings, s.assets), '%', false),
      metric('이자보상배율', times(s.operating, s.interest), '배', true),
    ],
  },
  {
    key: 'efficiency',
    metrics: [
      metric('재고자산회전율', times(s.cogs, s.inventory), '회', true),
      metric('매출채권회전율', times(s.revenue, s.receivables), '회', true),
      metric('매입채무회전율', times(s.cogs, s.payables), '회', false),
      metric('총자산회전율', times(s.revenue, s.assets), '회', true),
    ],
  },
  {
    key: 'cashflow',
    metrics: [
      metric('영업활동 현금흐름', s.cfo, '억', true),
      metric('투자활동 현금흐름', s.cfi, '억', false),
      metric('재무활동 현금흐름', s.cff, '억', false),
      metric('잉여현금흐름', each((i) => s.cfo[i] - s.capex[i]), '억', true),
    ],
  },
]

// 가상 주가 1년치(거래일 250일). 같은 씨앗으로 늘 같은 값을 만든다.
export const virtualPrices = (() => {
  let seed = 7
  const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
  const dates = []
  const close = []
  const day = new Date('2025-01-02')
  let price = 42000
  while (close.length < 250) {
    if (day.getDay() % 6 !== 0) {
      const drift = close.length < 110 ? -0.0006 : 0.0012 // 상반기 약세, 하반기 회복
      price *= Math.exp(drift + (rand() + rand() + rand() - 1.5) * 0.024)
      dates.push(day.toISOString().slice(0, 10))
      close.push(Math.round(price / 50) * 50)
    }
    day.setDate(day.getDate() + 1)
  }
  return { dates, close }
})()

// LLM에 보낼 숫자만 담은 요약
export const insightPayload = {
  years,
  analyses: Object.fromEntries(analyses.map((a) => [a.key, Object.fromEntries(a.metrics.map((m) => [`${m.label}(${m.unit})`, m.values]))])),
}

// LLM 요청이 실패했을 때 보여 주는 예시 해설(위 가상 숫자를 보고 쓴 것)
export const sampleInsight = {
  ko: {
    summary: '매출과 이익은 꾸준히 늘고 현금 창출력도 좋아졌지만, 설비 투자로 빚이 늘고 재고가 쌓이는 속도가 빨라졌습니다. 이익의 질은 좋아지는 중이나 재고와 부채 관리를 함께 봐야 합니다.',
    analyses: [
      { key: 'liquidity', level: 'good', comment: '유동비율이 161.5%에서 164.5%로 100%를 크게 넘어 1년 안에 갚을 빚을 감당할 여력이 있습니다. 다만 현금전환주기가 길어져 돈이 묶이는 기간이 늘었습니다.' },
      { key: 'profitability', level: 'good', comment: '영업이익률이 6.3%에서 8.3%로 올랐고, 2023년 적자 이후 ROE가 9.5%까지 회복했습니다.' },
      { key: 'leverage', level: 'caution', comment: '부채비율이 2024년 117%까지 올랐다가 108.5%로 내려왔고, 차입금의존도는 22.4%에서 26%로 높아졌습니다. 이자보상배율은 8.7배에서 7.5배로 낮아졌지만 이자를 낼 힘은 아직 충분합니다.' },
      { key: 'efficiency', level: 'caution', comment: '재고자산회전율이 5.4회에서 4.1회로 떨어져 재고가 팔리는 속도가 느려졌습니다.' },
      { key: 'cashflow', level: 'neutral', comment: '영업활동 현금흐름은 1,050억 원으로 늘었고, 2023~2024년 투자로 마이너스였던 잉여현금흐름이 2025년 400억 원 플러스로 돌아섰습니다.' },
    ],
    checks: ['재고가 늘어난 이유(수요 둔화인지, 미리 쌓아 둔 것인지)', '새로 빌린 돈의 만기와 이자율', '2024년 설비 투자가 언제부터 매출로 이어지는지'],
  },
  en: {
    summary: 'Revenue, profit, and cash generation keep improving, but borrowing rose with capital spending and inventory is building up faster. Earnings quality is improving, yet inventory and debt need watching.',
    analyses: [
      { key: 'liquidity', level: 'good', comment: 'The current ratio, 161.5% to 164.5%, is well above 100%, so short-term debts look covered. The cash conversion cycle is lengthening, though.' },
      { key: 'profitability', level: 'good', comment: 'Operating margin rose from 6.3% to 8.3%, and ROE recovered to 9.5% after the 2023 loss.' },
      { key: 'leverage', level: 'caution', comment: 'The debt ratio peaked at 117% in 2024 before easing to 108.5%, and borrowing dependence rose from 22.4% to 26%. Interest coverage fell from 8.7x to 7.5x but still leaves room.' },
      { key: 'efficiency', level: 'caution', comment: 'Inventory turnover fell from 5.4x to 4.1x, so stock is selling more slowly.' },
      { key: 'cashflow', level: 'neutral', comment: 'Operating cash flow grew to 105 billion won, and free cash flow turned to +40 billion won in 2025 after negative 2023-2024 years of investment.' },
    ],
    checks: ['Why inventory grew (weaker demand or stockpiling)', 'Maturity and rates of the new borrowings', 'When the 2024 capex starts adding revenue'],
  },
}
