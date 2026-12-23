# AX Solution

산업별 AI 전환(AX, AI Transformation) 솔루션을 소개하고, 그중 **생산 AX**와 **금융 AX**를 직접 써 볼 수 있게 만든 웹 서비스입니다.

- 생산 AX: 생산 데이터를 넣으면 수요 예측, 일정, 실적, 품질, 재고를 분석하고 AI가 생산 계획 초안을 씁니다.
- 금융 AX: 상장사 이름을 넣으면 공시와 재무제표에서 확인할 점을 쉬운 말로 정리하고, 재무 지표와 주가 추세를 분석합니다.

> 투자 권유가 아닙니다. 분석 결과는 판단을 돕는 참고 자료입니다.

## 주요 기능

### 공통

| 기능 | 설명 |
| --- | --- |
| 홈과 소개 페이지 | 산업별 솔루션, 기술 인사이트, 공시, 이벤트, 회사 소개. 한국어/영어 전환 |
| AI 솔루션 메뉴 | 화면 위쪽 "홈 / AI 솔루션"에서 각 AX 페이지로 이동 |
| AI 상담 창 | 질문을 Django로 보내면 서버가 SSAFY GMS(LLM)를 호출해 답변. 키는 서버에만 보관 |

### 생산 AX (`/solutions/production-ax`)

- **분석 패널 5가지**: 수요 예측, 생산 일정, 생산 실적, 품질, 재고. 조건을 바꾸면 판단 카드와 그래프가 바로 다시 계산됩니다.
- **AI 생산 계획**: 제품, 수량, 납기, 공정을 자연어로 적으면 LLM이 계획 초안을 씁니다. 빠진 정보는 지어내지 않고 되묻습니다.
- **수요 예측 CSV**: 제품별 월간 수요 CSV(6개월 이상)를 올리면 브라우저에서 4개월 추세를 계산합니다. 원본 파일은 서버로 보내지 않습니다.
- 패널은 누른 순서대로 아래에 쌓이고, 닫았다 열어도 입력값이 유지됩니다.

### 금융 AX (`/solutions/finance-ax`)

- **회사 분석**: 사업보고서와 공시에서 주가에 영향을 줄 수 있는 항목(실적, 부채, 감사의견, 배당, 최대주주 등)을 뽑아 설명합니다.
- **과거 주가 반응**: 같은 종류의 공시가 나왔을 때 1·5·20 거래일 동안 주가가 시장보다 얼마나 움직였는지 보여 줍니다.
- **분석 패널 6가지**

  | 패널 | 내용 |
  | --- | --- |
  | 유동성 | 매출 감소와 대금 회수 지연을 넣으면 현금이 버티는 기간을 계산 |
  | 수익성 | ROE를 순이익률, 자산회전율, 레버리지로 분해 |
  | 레버리지(안정성) | 금리 상승 시 이자보상배율 변화 |
  | 효율성(활동성) | 현금전환주기 타임라인과 단축 시 풀리는 현금 |
  | 현금흐름 | 성장률과 설비투자에 따른 잉여현금흐름 예측 |
  | 주가 추세 | 이동평균, 120일 추세선, 80% 범위, 20·60일 예측 |

- **AI 지표 해설**: 사용자가 동의하면 지표 숫자만 LLM에 보내 해설을 받습니다. 수치를 지어내거나 투자를 권하지 않도록 지시하고, 서버가 입력 형식을 검사합니다.

### 요청이 실패할 때

LLM 토큰이 부족하거나 외부 API 호출이 실패하면 저장해 둔 예시 결과를 보여 주고, 화면에 "예시"라고 표시합니다. 금융 AX에는 삼성전자, 카카오, 제이스코홀딩스의 실제 분석 결과(2026-12-23 기준)가 저장되어 있습니다.

## 기술 스택

| 구분 | 사용 기술 |
| --- | --- |
| 프론트엔드 | Vue 3, Vue Router, Vite |
| 백엔드 | Django 5.2, Django REST Framework |
| 데이터 | OpenDART API, 한국거래소 상장 목록, 네이버 증권 주가, pandas |
| AI | SSAFY GMS (OpenAI 호환 API) |

## 폴더 구조

```text
.
├─ config/            Django 설정, URL
├─ chat/              AI 상담, 생산 AI 계획 API, LLM 호출(llm_service.py)
├─ finance/           금융 AX API
│  ├─ report.py       한 회사의 분석 결과 생성
│  ├─ services/       DART 호출, 재무 비율, 공시 문장 비교, AI 지표 해설
│  └─ analysis/       과거 공시·주가 수집과 이벤트별 주가 반응 계산
└─ frontend/          Vue 화면
   └─ src/
      ├─ components/  홈, 소개 페이지, 생산 AX 패널
      └─ finance/     금융 AX 화면, 분석 패널, 예시 데이터
```

## 실행 방법

필요한 것: Python 3.12 이상, Node.js 20 이상

### 1. 환경 변수

`.env.example`을 복사해 `.env`를 만들고 값을 채웁니다. `.env`는 Git에 올라가지 않습니다.

```dotenv
DART_API_KEY=발급받은-DART-키        # https://opendart.fss.or.kr
GMS_API_KEY=발급받은-GMS-키
GMS_BASE_URL=https://gms.ssafy.io/gmsapi/api.openai.com/v1
GMS_MODEL=gpt-4o-mini
```

생산 AI 계획은 별도 설정을 씁니다. `.env.openai.local` 파일에 `OPENAI_API_KEY=키` 한 줄을 넣거나, 다른 OpenAI 호환 서비스를 쓰려면 환경 변수 `LLM_PROVIDER=openai-compatible`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`를 지정합니다.

키는 서버에서만 읽고, 프론트엔드 코드에는 넣지 않습니다.

### 2. 백엔드 (터미널 1)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

### 3. 프론트엔드 (터미널 2)

```powershell
cd frontend
npm install
npm run dev
```

http://localhost:5173 에 접속합니다. Vite가 `/api/` 요청을 Django(8000번 포트)로 넘겨 줍니다.

## API

| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| GET | `/api/csrf/` | CSRF 토큰 발급 |
| POST | `/api/chat/` | AI 상담 |
| POST | `/api/production/plan/` | 생산 계획 초안 생성 |
| POST | `/api/production/chat/` | 생산 계획 대화 |
| GET | `/api/finance/search/` | 상장사 검색 |
| GET | `/api/finance/report/` | 회사 분석 결과 |
| POST | `/api/finance/insight/` | AI 지표 해설 |

LLM을 부르는 API는 1분에 10번으로 제한되고, AI로 보내는 요청은 사용자 동의가 있어야 처리됩니다.

## 테스트

```powershell
python manage.py test finance chat
```

인터넷 연결 없이 돌아가며, 외부 API와 LLM 호출은 가짜 응답으로 대신합니다.

## 과거 주가 반응 계산

`finance/analysis/`의 스크립트로 계산합니다.

```powershell
python -m finance.analysis.collect dart     # 과거 공시·실적 수집
python -m finance.analysis.collect prices   # 주가 수집
python -m finance.analysis.events           # 이벤트별 반응 계산 → finance/data/event_stats.json
```

- 기준은 공시 접수일 전날 종가이고, 같은 기간 코스피(코스닥 종목은 코스닥) 수익률을 뺀 값입니다.
- 같은 일이 있었던 뒤의 움직임일 뿐, 그 일 때문에 움직였다는 뜻은 아닙니다.
- 지금 상장된 회사만 포함하므로 상장폐지된 회사의 사례는 빠져 있습니다.

## 보안과 개인정보

- API 키는 `.env`에만 두며 Git에 올리지 않습니다.
- AI 기능은 사용자가 동의한 뒤에만 외부 LLM으로 요청을 보내고, 요청 내용은 저장하지 않습니다.
- 생산 AI는 개인정보, 비밀번호, 주제와 무관한 요청을 보내기 전에 걸러 냅니다. 그래도 고객 정보, 도면, 영업 비밀 같은 민감한 데이터는 외부 LLM에 보내지 마세요.

## 한계

- 금융 AX의 재무 분석 패널 5개는 가상 회사 "예시전자"의 예시 데이터로 동작합니다. 주가 추세 패널은 검색한 회사의 실제 주가를 씁니다.
- 수요 예측은 단순 선형 추세이며 계절성과 외부 요인을 반영하지 않습니다.
