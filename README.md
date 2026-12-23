# PJT_AX_Solution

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
