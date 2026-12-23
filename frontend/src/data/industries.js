export const industries = {
  manufacturing: {
    applications: [
      {
        ko: {
          title: '생산 일정 최적화',
          detail: '긴급 주문이 들어오면 자재 입고일과 설비별 작업 전환 시간을 반영해 여러 일정을 비교합니다. 납기가 밀릴 주문을 확인하고 작업 순서를 조정합니다.',
          metric: '납기 준수율 · 작업 전환 시간',
        },
        en: {
          title: 'Production scheduling',
          detail: 'When a rush order arrives, compare schedules using material arrival dates and machine changeover times. Identify orders at risk of delay before resequencing jobs.',
          metric: 'On-time delivery · Changeover time',
        },
      },
      {
        ko: {
          title: '외관 품질 검사',
          detail: '카메라로 촬영한 부품을 색상별로 분류하고 도장 결함이 의심되는 위치를 표시합니다. 검사자는 해당 부위를 확대해 재작업 여부를 결정합니다.',
          metric: '검사 소요 시간 · 불량 유출률',
        },
        en: {
          title: 'Visual inspection',
          detail: 'Group parts by paint color and highlight possible coating defects in camera images. Inspectors can zoom in on each flagged area to decide whether it needs rework.',
          metric: 'Inspection time · Defect escape rate',
        },
      },
      {
        ko: {
          title: '설비 이상 감지',
          detail: '같은 제품을 만들 때의 진동과 전류를 평소 운전 기록과 비교합니다. 이상 신호가 반복되면 정비 이력과 대조해 먼저 점검할 설비를 정합니다.',
          metric: '비계획 정지 시간 · 평균 수리 시간',
        },
        en: {
          title: 'Equipment monitoring',
          detail: 'Compare vibration and current readings with past runs of the same product. Match recurring anomalies to maintenance records to prioritize equipment checks.',
          metric: 'Unplanned downtime · Mean repair time',
        },
      },
    ],
    sources: [
      {
        date: '2026-04-02',
        url: 'https://www.lge.co.kr/story/newsroom/235936',
        ko: {
          publisher: 'LG전자 뉴스룸',
          title: '냉장고 부품 도장 라인에 AI 비전 검사를 적용하다',
          summary: 'LG전자는 협력사가 부품 색상 분류를 자동화하고 미세 결함을 찾아내면서 도장 불량률을 약 70% 줄였다고 밝혔습니다.',
        },
        en: {
          publisher: 'LG Electronics',
          title: 'AI vision on a refrigerator parts coating line',
          summary: 'LG reports that a supplier reduced its coating defect rate by about 70% after automating color sorting and identifying small surface defects.',
        },
      },
      {
        date: '2026-01-15',
        url: 'https://www.weforum.org/media/global-lighthouse-network-recognizes-23-new-sites-launches-ai-platform-for-industrial-transformation',
        ko: {
          publisher: '세계경제포럼',
          title: '신규 등대공장 23곳이 생산과 공급망을 바꾼 방법',
          summary: '세계경제포럼은 소량 주문에 대응해 실시간 주문 관리와 AI 생산 계획을 연계한 메이디 우후 사업장 등 23곳을 소개했습니다.',
        },
        en: {
          publisher: 'World Economic Forum',
          title: 'How 23 new Lighthouse sites are changing production and supply chains',
          summary: 'The network highlights Midea Wuhu, which combined real-time order management with AI scheduling to handle small batches, alongside 22 other sites.',
        },
      },
    ],
  },
  finance: {
    applications: [
      {
        ko: {
          title: '이상 거래 탐지',
          detail: '여러 계좌를 짧은 시간에 거쳐 가는 자금 흐름을 찾습니다. 담당자는 연결된 거래와 경보 사유를 함께 살펴보고 추가 확인이 필요한 건을 선별합니다.',
          metric: '이상 거래 탐지율 · 오탐률',
        },
        en: {
          title: 'Transaction monitoring',
          detail: 'Trace funds moving through multiple accounts in quick succession. Investigators can review linked transfers and the reason for each alert to decide which cases warrant a closer look.',
          metric: 'Detection rate · False positive rate',
        },
      },
      {
        ko: {
          title: '내부 규정 검색',
          detail: '직원이 업무 절차를 질문하면 열람 권한이 있는 지침과 매뉴얼에서 관련 조항을 찾습니다. 답변 옆에 시행일과 원문을 표시해 최신 규정인지 확인할 수 있습니다.',
          metric: '근거 조항 일치율 · 검색 시간',
        },
        en: {
          title: 'Policy search',
          detail: 'Find relevant clauses in manuals and policies that each employee can access. Show the original text and effective date beside each answer so staff can check the current rule.',
          metric: 'Citation accuracy · Search time',
        },
      },
      {
        ko: {
          title: '금융 자료 분석',
          detail: '시장 동향을 조사할 때 보고서와 통계표에서 같은 지표를 모읍니다. 기준 시점과 단위가 다른 수치를 표시해 분석가가 원자료를 대조할 수 있도록 합니다.',
          metric: '수치 추출 정확도 · 검토 시간',
        },
        en: {
          title: 'Financial research',
          detail: 'Collect the same indicator across market reports and statistical tables. Flag differences in units and reporting periods for analysts to verify against the original data.',
          metric: 'Extraction accuracy · Review time',
        },
      },
    ],
    sources: [
      {
        date: '2026-03-27',
        url: 'https://www.bok.or.kr/portal/bbs/P0000596/view.do?menuNo=200452&nttId=10097176',
        ko: {
          publisher: '한국은행',
          title: '한국은행의 내부망 AI 플랫폼 BOKI',
          summary: '한국은행은 2025년도 연차보고서에서 내부 규정 질의응답, 조사연구 지원, 데이터 검색과 분석 등 BOKI의 다섯 가지 업무 기능을 설명했습니다.',
        },
        en: {
          publisher: 'Bank of Korea',
          title: 'BOKI, the Bank of Korea’s internal AI platform',
          summary: 'The 2025 annual report describes five applications on the bank’s internal network, including policy lookup, research assistance and data analysis.',
        },
      },
      {
        date: '2025-06-05',
        url: 'https://www.bis.org/publications/project-hertha-identifying-financial-crime-patterns-real-time-retail-payment-systems',
        ko: {
          publisher: '국제결제은행',
          title: '프로젝트 헤르타가 여러 금융기관의 거래를 함께 분석한 이유',
          summary: '가상 계좌 180만 개를 이용한 모의실험에서 금융기관은 지급 시스템의 분석 결과를 활용했을 때 불법 거래 연루 계좌를 12% 더 찾아냈습니다.',
        },
        en: {
          publisher: 'Bank for International Settlements',
          title: 'Why Project Hertha looked across financial institutions',
          summary: 'In a simulation with 1.8 million synthetic accounts, banks and payment providers identified 12% more illicit accounts when they used payment system analytics.',
        },
      },
    ],
  },
  semiconductor: {
    applications: [
      {
        ko: {
          title: '가상 계측',
          detail: '장비 센서 기록과 실제 측정값을 학습해 직접 측정하지 않은 웨이퍼의 공정 결과를 추정합니다. 예측 오차가 커지는 구간은 추가 측정 대상으로 표시합니다.',
          metric: '예측 오차 · 추가 측정 건수',
        },
        en: {
          title: 'Virtual metrology',
          detail: 'Train a model on tool signals and physical measurements to estimate results for unmeasured wafers. Flag process conditions with rising prediction errors for more sampling.',
          metric: 'Prediction error · Additional measurements',
        },
      },
      {
        ko: {
          title: '장비 간 편차 분석',
          detail: '같은 공정을 수행한 장비들의 결과를 비교해 특정 장비에서만 반복되는 편차를 찾습니다. 정비 시점과 설정 변경 이력을 함께 보며 원인 후보를 좁힙니다.',
          metric: '장비 간 편차 · 이상 감지 시간',
        },
        en: {
          title: 'Tool matching',
          detail: 'Compare tools running the same process to find persistent deviations on one machine. Check maintenance dates and setting changes to narrow down possible causes.',
          metric: 'Tool-to-tool variation · Time to detect',
        },
      },
      {
        ko: {
          title: '결함 검사 최적화',
          detail: '웨이퍼 검사 영상에서 결함이 의심되는 좌표를 추려 전자빔 정밀 검사 순서를 제안합니다. 표본 재검사로 놓친 결함이 있는지 확인합니다.',
          metric: '시간당 검사량 · 결함 미검출률',
        },
        en: {
          title: 'Defect inspection',
          detail: 'Identify suspect locations in wafer images and prioritize them for high-resolution electron-beam inspection. Recheck samples to measure how often defects escape detection.',
          metric: 'Inspection throughput · Miss rate',
        },
      },
    ],
    sources: [
      {
        date: '2026-06-12',
        url: 'https://www.asml.com/en/company/stories/2026/machines-behind-machines',
        ko: {
          publisher: 'ASML',
          title: '전자빔 검사에서 정밀도와 처리량을 함께 확보하는 방법',
          summary: 'ASML은 AI로 영상 품질을 개선하고 검사할 위치와 방식을 정하는 기술, 장비 오류 기록에서 원인을 찾는 기술을 소개했습니다.',
        },
        en: {
          publisher: 'ASML',
          title: 'Balancing precision and throughput in electron-beam inspection',
          summary: 'ASML explains how AI improves image quality, guides the selection of inspection sites and methods, and helps engineers interpret machine error logs.',
        },
      },
      {
        date: '2026-02-19',
        url: 'https://news.skhynix.com/en/sk-hynix-and-gauss-labs-present-ai-based-semiconductor-virtual-metrology-research-at-spie-al-2026/',
        ko: {
          publisher: 'SK하이닉스',
          title: '가상 계측으로 장비 차이와 회로층 정렬 오차를 추적하다',
          summary: 'SK하이닉스와 가우스랩스는 양산 데이터를 바탕으로 장비 간 차이를 감지하고 회로층 정렬 오차 예측에 각 변수가 미친 영향을 분석했습니다.',
        },
        en: {
          publisher: 'SK hynix',
          title: 'Tracing tool differences and layer alignment errors with virtual metrology',
          summary: 'SK hynix and Gauss Labs used production data to detect tool differences and quantify how each input affected predictions of alignment errors between circuit layers.',
        },
      },
    ],
  },
  pharma: {
    applications: [
      {
        ko: {
          title: '이물·외관 검사',
          detail: '검사 영상에서 정상적인 외관 차이와 이물로 의심되는 부분을 구분합니다. 판단이 어려운 이미지는 원본과 함께 검사자에게 보내 재검토하도록 합니다.',
          metric: '결함 미검출률 · 재검사 비율',
        },
        en: {
          title: 'Visual inspection',
          detail: 'Distinguish normal variations in appearance from possible foreign particles. Route ambiguous images and their originals to an inspector for a second review.',
          metric: 'Miss rate · Reinspection rate',
        },
      },
      {
        ko: {
          title: '제조 기록 검토',
          detail: '제조번호를 기준으로 작업 기록과 품질 시험 결과를 모아 누락되거나 서로 맞지 않는 항목을 표시합니다. 품질 담당자가 해당 원본과 수정 이력을 확인합니다.',
          metric: '누락 항목 탐지율 · 기록 검토 시간',
        },
        en: {
          title: 'Batch record review',
          detail: 'Group manufacturing records and test results by batch number and flag missing or inconsistent entries. Quality teams can check the original documents and their revision history.',
          metric: 'Omission detection rate · Review time',
        },
      },
      {
        ko: {
          title: 'AI 모델 변경 관리',
          detail: '검사에 사용한 모델 버전과 평가 데이터, 검토자 판정을 연결합니다. 모델을 변경할 때 같은 표본에서 판정이 달라진 항목을 찾아 품질팀이 검토합니다.',
          metric: '버전별 판정 일치율 · 이력 누락 건수',
        },
        en: {
          title: 'Model change control',
          detail: 'Link each inspection to the model version, evaluation data and reviewer decision. When a model changes, show quality teams where the new version disagrees on the same samples.',
          metric: 'Agreement across versions · Missing records',
        },
      },
    ],
    sources: [
      {
        date: '2026-06-11',
        url: 'https://samsungbiologics.com/kr/media/bio-story/interview-what-enables-consistent-execution-throughout-the-manufacturing-lifecycle',
        ko: {
          publisher: '삼성바이오로직스',
          title: '바이오의약품 제조 현장의 AI 이물 검사와 데이터 관리',
          summary: '검사와 품질 보증 담당자들이 미세한 외관 차이와 결함을 구분하는 딥러닝의 역할, 전자 기록의 변경 이력을 관리하는 이유를 설명합니다.',
        },
        en: {
          publisher: 'Samsung Biologics',
          title: 'AI visual inspection and data oversight in pharmaceutical manufacturing',
          summary: 'Inspection and quality specialists discuss how deep learning can separate small variations from defects and why electronic records need a traceable history.',
        },
      },
      {
        date: '2026-01-14',
        url: 'https://www.ema.europa.eu/en/about-us/how-we-work/data-regulation-big-data-other-sources/artificial-intelligence/artificial-intelligence-guidance',
        ko: {
          publisher: '유럽의약품청 · 미국 FDA',
          title: '의약품 개발에 AI를 활용할 때 고려할 10가지 원칙',
          summary: '두 기관은 AI의 사용 목적을 명확히 정하고 데이터 출처와 처리 과정을 기록하며 모델의 성능을 지속적으로 평가하는 원칙을 제시했습니다.',
        },
        en: {
          publisher: 'EMA · US FDA',
          title: 'Ten principles for using AI in drug development',
          summary: 'The agencies recommend defining the intended use of AI, documenting data provenance and processing, and assessing model performance throughout its life cycle.',
        },
      },
    ],
  },
}
