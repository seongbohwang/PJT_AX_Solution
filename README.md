# PJT_AX_Solution

## AI consultation widget

The home and Production AX chat widget sends the current question and the selected
language to Django at `/api/chat/`. Django calls SSAFY GMS using a server-side
`GMS_API_KEY`. Set it in the Django environment or in the Git-ignored `.env` file
next to `manage.py`.

```dotenv
GMS_API_KEY=your-ssafy-gms-key
GMS_BASE_URL=https://gms.ssafy.io/gmsapi/api.openai.com/v1
GMS_MODEL=gpt-4o-mini
```

`GMS_BASE_URL` and `GMS_MODEL` are optional. The URL must use the SSAFY GMS HTTPS
gateway. Django reads the file on each request, and process
environment variables take precedence. Keep the key out of frontend files.
The widget never falls back to the production planning key or a demo answer.
Run both servers using the commands below. A missing key returns HTTP 503.
If GMS denies access, check the key and the account's model permissions.
A `gms_tokens_exhausted` response (HTTP 429) indicates that the GMS key needs
more tokens. After replenishing the balance or replacing the key in `.env`,
send the question again.

## Production scheduling assistant

The production scheduling page accepts a natural-language prompt and conversation,
then asks the configured LLM provider to draft a production plan. Include relevant
details such as product, quantity, due date, process sequence, and available equipment.
The assistant asks follow-up questions rather than inventing missing quantities,
deadlines, machine availability, or production rates. Before using production AI, the
user must explicitly consent to sending the prompt and conversation to the provider.
The app does not persist this request data. The endpoint rejects unrelated topics and
obvious personal/contact data, credentials, and prompt override requests before calling
the provider. These checks reduce risk but cannot guarantee that a third-party LLM
provider will not retain or expose submitted data. Do not send customer/personal data,
drawings, trade secrets, credentials, or other sensitive production data to an external
provider; use an approved private or local LLM instead.

For demand forecasting, upload a CSV with product-level monthly quantity history
(at least six observed months). The browser calculates a four-month linear-trend
reference projection from the latest 12 available observations; it does not model
seasonality or external drivers. The original CSV stays in the browser, and only
summarized actuals and projections are included in an LLM request after consent.
Catalog files without monthly product demand data show an unavailable state instead
of fabricated forecasts.

## Run Production AX on Windows

In the project root, set `OPENAI_API_KEY` in the Django process environment or
put a single line `OPENAI_API_KEY=your-key` in `.env.openai.local` next to
`manage.py`. This local file stores the key in plain text and is ignored by Git.
Never put this key in the frontend or share it. The production endpoints use
OpenAI with `gpt-5.4-mini` by default and read the local key on each request.
Explicit `LLM_API_KEY` and `OPENAI_API_KEY` environment variables take precedence.

Start Django in one PowerShell terminal and leave it running.

```powershell
& .\.venv\Scripts\python.exe -B manage.py runserver 127.0.0.1:8000
```

In a second terminal at the project root, start the frontend.

```powershell
npm.cmd --prefix frontend run dev -- --host 127.0.0.1 --strictPort
```

Open http://127.0.0.1:5173/solutions/production-ax. The Vite proxy routes
`/api/` to Django. If `/api/csrf/` fails, check that Django is listening on
port 8000. A 503 with `llm_not_configured` means Django is reachable but the
provider configuration is incomplete.

For another OpenAI-compatible service, set `LLM_PROVIDER` to `openai-compatible` and
provide `LLM_BASE_URL`, `LLM_MODEL`, and `LLM_API_KEY`. A local-compatible endpoint
on `localhost` may omit the key. Production AI endpoints return an explicit
configuration error if `LLM_PROVIDER` is explicitly set to `demo`.

## 금융 AX (`feature/finance-ax`)

상장사 이름을 넣으면 사업보고서와 공시에서 주가에 영향을 줄 수 있는 항목을 뽑아 쉽게 풀어 주고, 과거에 같은 일이 있었을 때 주가가 시장보다 얼마나 오르내렸는지 보여 줍니다. 화면은 `/solutions/finance-ax`입니다.

### 실행

```powershell
# 백엔드
python -m venv venv
venv\Scripts\Activate.ps1              # PowerShell (cmd는 venv\Scripts\activate.bat)
pip install -r requirements.txt
copy .env.example .env                 # DART_API_KEY를 채우기 (opendart.fss.or.kr에서 발급)
python manage.py runserver

# 프론트엔드 (다른 터미널)
cd frontend
npm install
npm run dev                            # http://localhost:5173/solutions/finance-ax
```

### 구성

| 위치 | 하는 일 |
| --- | --- |
| `finance/report.py` | 한 회사의 해설을 만드는 곳. API가 부른다 |
| `finance/views.py`, `finance/urls.py` | `/api/finance/search/`, `/api/finance/report/` |
| `finance/services/` | DART 호출(`dart.py`), 재무 비율·주가·공시(`risk.py`), 사업보고서 문장 비교(`wording.py`), 신호 요약(`brief.py`) |
| `finance/analysis/kinds.py` | 공시 제목과 실적으로 이벤트를 나누는 규칙 |
| `finance/analysis/collect.py` | 과거 공시·실적·주가 수집 (`python -m finance.analysis.collect dart`, `... prices`) |
| `finance/analysis/events.py` | 이벤트별 과거 주가 반응 계산 → `finance/data/event_stats.json` |
| `frontend/src/finance/` | 화면 (`FinanceAX.vue`)과 그래프 |

### 과거 주가 반응 계산 방법

- 기준은 공시 접수일 전날 종가입니다. 접수일부터 1, 5, 20번째 거래일까지의 수익률에서 같은 기간 코스피(코스닥 종목은 코스닥) 수익률을 뺍니다.
- 적중률은 2023년까지의 중간값 방향(오름/내림)이 2024년 이후 사례에서 맞은 비율입니다.
- 같은 일이 있었던 뒤의 움직임일 뿐, 그 일 때문에 움직였다는 뜻이 아닙니다. 지금 상장된 회사만 들어가므로 상장폐지된 회사의 사례는 빠져 있습니다.

### 테스트

```powershell
python manage.py test finance          # 인터넷 없이 돈다
```

투자 권유가 아닙니다. DART 키는 `.env`에만 넣고 올리지 마세요.
