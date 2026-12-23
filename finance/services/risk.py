"""상장사 한 곳을 같은 업종과 비교하고, 주가가 크게 떨어진 때의 상황을 모은다. 예측은 하지 않는다."""
import re                                                 # 글자 규칙을 다루는 도구
from concurrent.futures import ThreadPoolExecutor         # 여러 요청을 함께 보내는 도구
import numpy as np                                        # 숫자 계산 도구
import pandas as pd                                       # 표를 다루는 도구
import requests                                           # 인터넷 요청 도구
from . import dart                                        # OpenDART 호출

HEAD = {"User-Agent": "Mozilla/5.0"}                      # 일반 브라우저처럼 요청
WINDOW = 60                                               # 하락을 재는 기간(거래일, 약 3개월)
PEERS = 10                                                # 비슷한 규모로 고를 최대 기업 수
# 지표: (높을수록 좋은가, 이 값을 벗어나면 불안정으로 볼 기준)
METRICS = {"부채비율": (False, 200), "유동비율": (True, 100), "영업이익률": (True, 0),
           "순이익률": (True, 0), "매출증가율": (True, -10), "영업현금흐름률": (True, 0)}
NAMES = {"자산총계": "자산", "부채총계": "부채", "자본총계": "자본", "유동자산": "유동자산", "유동부채": "유동부채",
         "매출액": "매출", "영업이익": "영업이익", "당기순이익(손실)": "순이익", "당기순이익": "순이익"}  # DART 이름 → 짧은 이름
KEY = re.compile(r"유상증자|무상감자|감자결정|전환사채|신주인수권부사채|교환사채|횡령|배임|소송|감사의견|의견거절|회생|파산|부도|공동관리|"
                 r"상장폐지|관리종목|거래정지|영업정지|생산중단|잠정|손익구조|합병|분할|양도|양수|불성실|조회공시|최대주주변경|공급계약.*해지")  # 먼저 볼 공시
NOISE = re.compile(r"소유상황보고서|대량보유|기업설명회|의결권|주주총회|증권발행실적|투자설명서|일괄신고|대규모기업집단|기업지배구조|결산실적공시예고")  # 일상적인 공시

# 같은 업종만으로 비교할 회사가 부족할 때 함께 볼 관련 업종(네이버 증권 업종 이름)
RELATED = [
    ["자동차", "자동차부품"], ["건설", "건축자재", "건축제품"], ["철강", "비철금속"], ["화학", "포장재", "종이와목재"],
    ["반도체와반도체장비", "디스플레이패널", "디스플레이장비및부품", "전자제품", "핸드셋", "컴퓨터와주변기기", "사무용전자제품", "전자장비와기기", "통신장비"],
    ["전기제품", "전기장비"], ["기계", "조선", "우주항공과국방"], ["석유와가스", "에너지장비및서비스"],
    ["전기유틸리티", "가스유틸리티", "복합유틸리티"], ["무선통신서비스", "다각화된통신서비스"],
    ["항공사", "해운사", "항공화물운송과물류", "도로와철도운송", "운송인프라"], ["담배", "음료", "식품"],
    ["백화점과일반상점", "전문소매", "식품과기본식료품소매", "인터넷과카탈로그소매", "판매업체", "무역회사와판매업체"],
    ["양방향미디어와서비스", "소프트웨어", "IT서비스"], ["방송과엔터테인먼트", "광고", "출판", "게임엔터테인먼트"],
    ["제약", "생물공학", "생명과학도구및서비스"], ["건강관리장비와용품", "건강관리업체및서비스", "건강관리기술"],
    ["섬유,의류,신발,호화품", "화장품", "가정용품", "가정용기기와용품", "가구", "레저용장비와제품", "문구류"],
    ["호텔,레스토랑,레저", "교육서비스", "다각화된소비자서비스"], ["생명보험", "손해보험"], ["은행", "카드", "기타금융", "증권", "창업투자"],
]
FINANCE = {"은행", "카드", "기타금융", "증권", "창업투자", "생명보험", "손해보험"}  # 빚과 매출의 의미가 다른 업종


def _get(url, **params):
    """외부 자료를 받는다. 실패하면 이해하기 쉬운 오류로 바꾼다."""
    try:                                                               # 요청 시도
        r = requests.get(url, params=params, headers=HEAD, timeout=30) # 요청 보내기
        r.raise_for_status()                                           # 실패 응답이면 오류로
        return r                                                       # 응답
    except requests.RequestException as e:                             # 연결 문제
        raise RuntimeError(f"외부 자료 연결 실패({type(e).__name__}). 잠시 뒤 다시 시도하세요.") from None  # 안내


def naver_industries():
    """네이버 증권의 업종을 종목코드 → 업종 이름으로 받는다."""
    url = "https://m.stock.naver.com/api/stocks/industry"              # 업종 주소
    def ask(g):                                                        # 업종마다
        codes, pages = set(), -(-g["totalCount"] // 100)               # 종목코드, 쪽 수
        for _ in range(4):                                             # 장중에는 순서가 바뀌어 빠질 수 있으므로 다시 받기
            for page in range(1, pages + 1):                           # 쪽마다
                codes |= {s["itemCode"] for s in _get(f"{url}/{g['no']}", page=page, pageSize=100).json()["stocks"]}  # 모으기
            if len(codes) >= g["totalCount"]:                          # 다 모았으면
                break                                                  # 그만
        return {c: g["name"] for c in codes}                           # 돌려주기
    try:                                                               # 형식이 바뀔 수 있으므로
        groups = [g for g in _get(url, page=1, pageSize=100).json()["groups"] if g["name"] != "기타"]  # ETF 등이 모인 기타는 빼기
        with ThreadPoolExecutor(5) as ex:                              # 함께 보내기
            return {c: n for part in ex.map(ask, groups) for c, n in part.items()}  # 합치기
    except (RuntimeError, KeyError, TypeError, ValueError):            # 못 받으면
        return {}                                                      # 거래소 업종을 대신 쓰게 하기


def listed_table():
    """상장사 목록에 업종과 DART 고유번호를 붙인다. 업종은 네이버 증권, 없으면 한국거래소 분류를 쓴다."""
    with ThreadPoolExecutor(2) as ex:                                  # 오래 걸리는 두 가지를 함께 받기
        names, firms = ex.submit(naver_industries), ex.submit(dart.companies)  # 네이버 업종, DART 목록
        r = _get("https://kind.krx.co.kr/corpgeneral/corpList.do", method="download", searchType="13")  # 상장법인 목록
        names, firms = names.result(), firms.result()                  # 끝날 때까지 기다리기
    r.encoding = "euc-kr"                                              # 한글이 깨지지 않게
    rows = [[re.sub(r"<.*?>", "", c).strip() for c in re.findall(r"<td.*?>(.*?)</td>", tr, re.S)] for tr in r.text.split("<tr>")]  # 표 읽기
    t = pd.DataFrame([[x[2], x[0], x[1], x[3], x[6]] for x in rows if len(x) >= 7],
                     columns=["종목코드", "회사", "시장", "업종", "결산월"])  # 필요한 칸만
    if t.empty:                                                        # 형식이 바뀌었으면
        raise RuntimeError("한국거래소 업종 목록을 읽지 못했습니다.")   # 안내
    t["업종"] = t["종목코드"].map(names).fillna(t["업종"])  # 비교하기 좋은 업종으로 바꾸기
    codes = pd.DataFrame(firms, columns=["고유번호", "정식명", "종목코드"])  # DART 목록
    return t[t["시장"] != "코넥스"].merge(codes, on="종목코드").drop_duplicates("종목코드").reset_index(drop=True)  # 합치기


def period_on(day):
    """그날 이미 공개됐을 가장 최근 보고서. 제출 기한에 며칠 여유를 둬 미래 정보를 쓰지 않는다."""
    day = pd.Timestamp(day)                                            # 날짜로 바꾸기
    y = day.year                                                       # 연도
    for month, date, year, code in [(11, 20, y, "11014"), (8, 20, y, "11012"), (5, 20, y, "11013"), (4, 5, y - 1, "11011")]:  # 늦은 것부터
        if day >= pd.Timestamp(y, month, date):                        # 공개된 뒤이면
            return year, code                                          # 이 보고서
    return y - 1, "11014"                                              # 연초에는 지난해 3분기


def before(period):
    """바로 앞 보고서."""
    year, code = period                                                # 연도와 종류
    return {"11011": (year, "11014"), "11014": (year, "11012"), "11012": (year, "11013"), "11013": (year - 1, "11011")}[code]  # 한 단계 앞


def label(period):
    """보고서를 '2024년 3분기 누적'처럼 읽기 쉽게 쓴다."""
    return f"{period[0]}년 " + {"11013": "1분기", "11012": "상반기", "11014": "3분기 누적", "11011": "연간"}[period[1]]  # 이름


def _ratios(t):
    """금액을 회사 규모와 상관없이 비교할 수 있는 비율(%)로 바꾼다."""
    def div(a, b):                                                     # 분모가 0 이하이면 빈칸
        return t[a] / t[b].where(t[b] > 0) * 100                       # 나누기
    t["부채비율"], t["유동비율"] = div("부채", "자본"), div("유동자산", "유동부채")  # 안정성
    t["영업이익률"], t["순이익률"] = div("영업이익", "매출"), div("순이익", "매출")  # 수익성
    t["매출증가율"] = (t["매출"] / t["작년매출"].where(t["작년매출"] > 0) - 1) * 100  # 성장성
    t["영업현금흐름률"] = div("영업현금흐름", "매출")                    # 현금
    return t                                                           # 비율이 붙은 표


def _sofar(it, when):
    """손익의 그해 누적 금액. 누적 칸이 비었으면 당기 칸을 쓴다. when은 thstrm(올해) 또는 frmtrm(작년)."""
    v = dart.to_number(it.get(when + "_add_amount"))                   # 누적 금액
    return v if not np.isnan(v) else dart.to_number(it.get(when + "_amount"))  # 없으면 당기 금액


def snapshot(corps, period):
    """여러 회사의 주요 계정을 한 번에 받는다. 손익은 그해 누적, 연결이 없으면 개별 기준이다."""
    def ask(part):                                                     # 100곳씩 요청
        d = dart.call("fnlttMultiAcnt.json", corp_code=",".join(part), bsns_year=str(period[0]), reprt_code=period[1]).json()  # 받기
        if d.get("status") not in ("000", "013"):                      # 013은 '자료 없음'
            raise RuntimeError(f"OpenDART 오류 {d.get('status')}: {d.get('message')}")  # 이유 알리기
        return d.get("list", [])                                       # 항목들
    parts = [corps[i:i + 100] for i in range(0, len(corps), 100)]      # 100곳씩 나누기
    with ThreadPoolExecutor(4) as ex:                                  # 함께 보내기
        items = [i for part in ex.map(ask, parts) for i in part]       # 모으기
    got = {}                                                           # (회사, 연결/개별) → 금액
    for i in items:                                                    # 항목마다
        name = NAMES.get(re.sub(r"\s", "", i["account_nm"]))           # 쓰는 계정인지
        if not name:                                                   # 아니면
            continue                                                   # 넘어가기
        row = got.setdefault((i["corp_code"], i["fs_div"]), {})        # 회사 자리
        row.setdefault(name, _sofar(i, "thstrm"))                      # 올해 금액
        if name == "매출":                                             # 증가율을 위해
            row.setdefault("작년매출", _sofar(i, "frmtrm"))            # 작년 같은 기간
    rows = {c: got.get((c, "CFS")) or got.get((c, "OFS")) for c in corps}  # 연결 우선
    cols = [*dict.fromkeys(NAMES.values()), "작년매출", "영업현금흐름"] # 열 순서
    return _ratios(pd.DataFrame({k: v for k, v in rows.items() if v}).T.reindex(columns=cols).astype(float))  # 표로


def snapshots(corps, periods):
    """여러 시기의 재무를 함께 받는다. {보고서: 표}"""
    with ThreadPoolExecutor(3) as ex:                                  # 세 시기씩 함께 받기
        return dict(zip(periods, ex.map(lambda p: snapshot(corps, p), periods)))  # 시기별로 정리


def with_cash(table, corps, period):
    """영업현금흐름을 채운다. 주요 계정에 빠진 매출·이익도 전체 재무제표에서 보충한다."""
    def ask(c):                                                        # 회사마다
        for fs in ("CFS", "OFS"):                                      # 연결 먼저, 없으면 개별
            d = dart.call("fnlttSinglAcntAll.json", corp_code=c, bsns_year=str(period[0]), reprt_code=period[1], fs_div=fs).json()  # 받기
            if d.get("status") == "000":                               # 있으면
                return c, d["list"]                                    # 돌려주기
            if d.get("status") != "013":                               # 자료 없음이 아닌 오류이면
                raise RuntimeError(f"OpenDART 오류 {d.get('status')}: {d.get('message')}")  # 이유 알리기
        return c, []                                                   # 없음
    t = table.copy()                                                   # 원본은 그대로
    with ThreadPoolExecutor(5) as ex:                                  # 함께 보내기
        found = list(ex.map(ask, [c for c in corps if c in t.index]))  # 모으기
    short = {"당기순이익": "순이익", "자산총계": "자산", "부채총계": "부채"}  # 이름 맞추기
    for c, items in found:                                             # 회사마다
        for i in items:                                                # 항목마다
            name = dart.account_name(i)                                # 계정 이름
            name = short.get(name, name)                               # 짧은 이름으로
            if name in t and i["sj_div"] in ("BS", "IS", "CIS", "CF") and pd.isna(t.at[c, name]):  # 빈칸이면
                t.at[c, name] = _sofar(i, "thstrm")                    # 채우기
                if name == "매출":                                     # 매출은
                    t.at[c, "작년매출"] = _sofar(i, "frmtrm")          # 작년 것도 채우기
    return _ratios(t)                                                  # 비율 다시 계산


def average(values):
    """업종 평균. 5곳 이상이면 위아래 10%씩(최소 한 곳씩) 빼서 극단적인 회사에 끌려가지 않게 한다."""
    v = np.sort(pd.Series(values, dtype=float).dropna().to_numpy())    # 빈칸 빼고 정렬
    k = max(len(v) // 10, 1) if len(v) >= 5 else 0                     # 한쪽에서 뺄 수
    return v[k:len(v) - k].mean() if len(v) else np.nan                # 평균


def similar(table, me):
    """같은 업종에서 자산이 1/3~3배인 회사를 가까운 순으로 고른다. (목록, 규모가 비슷한지)"""
    if not table.at[me, "자산"] > 0:                                   # 내 자산을 모르면
        return [], False                                               # 고를 수 없음
    size = table["자산"].where(table["자산"] > 0).drop(me).dropna() / table.at[me, "자산"]  # 나와의 배수
    order = np.log(size).abs().sort_values()                           # 배수가 1에 가까운 순
    near = order[order <= np.log(3)]                                   # 3배 안쪽
    return (list(near.index[:PEERS]), True) if len(near) >= 3 else (list(order.index[:5]), False)  # 부족하면 가까운 5곳


def related(industry):
    """함께 비교할 수 있는 관련 업종들. 자기 업종을 포함한다."""
    return next((g for g in RELATED if industry in g), [industry])     # 없으면 자기 업종만


def grade(row, base, peers=None):
    """지표마다 업종 평균보다 높은지, 안정적인지 판정한다. (표, 종합)"""
    rows = []                                                          # 결과
    for k, (good_high, line) in METRICS.items():                       # 지표마다
        v, broke = row[k], k == "부채비율" and row["자본"] <= 0         # 값, 자본잠식 여부
        avg = average(base[k]) if k in base else np.nan                # 업종 평균
        near = average(peers[k]) if peers is not None and len(peers) else np.nan  # 비슷한 규모 평균
        ref = avg if not np.isnan(avg) else near                       # 업종 평균이 없으면 비슷한 규모로
        if np.isnan(v) and not broke:                                  # 값이 없으면
            rows.append([k, v, avg, near, "자료 없음", "판단 안 함"])  # 판단하지 않기
            continue                                                   # 다음 지표
        gap = np.inf if broke else v - ref                             # 평균과의 차이
        same = np.isnan(gap) or abs(gap) <= max(abs(ref) * 0.1, 1)     # 10% 또는 1%p 안쪽이면 비슷
        level = "자본잠식" if broke else "비교 불가" if np.isnan(gap) else "비슷" if same else "높음" if gap > 0 else "낮음"  # 높고 낮음
        bad = broke or (v < line if good_high else v > line)           # 절대 기준을 벗어났는지
        worse = not same and (gap < 0) == good_high                    # 평균보다 나쁜지
        rows.append([k, v, avg, near, level, "불안정" if bad else "주의" if worse else "안정"])  # 결과
    t = pd.DataFrame(rows, columns=["지표", "이 회사", "업종 평균", "비슷한 규모 평균", "업종 대비", "상태"])  # 표
    n = (t["상태"] == "불안정").sum()                                  # 불안정한 지표 수
    known = (t["상태"] != "판단 안 함").sum()                          # 판단한 지표 수
    return t, "판단 어려움" if known < 3 else "불안정" if n >= 3 else "주의" if n else "안정"  # 종합


def prices(code, start, end):
    """날짜별 종가(액면분할 등이 반영된 값). KOSPI, KOSDAQ도 받을 수 있다."""
    r = _get("https://api.finance.naver.com/siseJson.naver", symbol=code, requestType=1, timeframe="day",
             startTime=f"{pd.Timestamp(start):%Y%m%d}", endTime=f"{pd.Timestamp(end):%Y%m%d}")  # 네이버 증권
    rows = re.findall(r'\["(\d{8})",[^,\]]*,[^,\]]*,[^,\]]*,\s*([\d.]+)', r.text)  # 날짜와 종가
    s = pd.Series([float(p) for _, p in rows], index=pd.to_datetime([d for d, _ in rows], format="%Y%m%d"), name=code, dtype=float)  # 줄 세우기
    return s[s > 0]                                                    # 0은 빼기


def many_prices(codes, start, end):
    """여러 종목의 종가를 날짜 × 종목 표로 받는다."""
    with ThreadPoolExecutor(5) as ex:                                  # 함께 보내기
        got = list(ex.map(lambda c: prices(c, start, end), codes))     # 모으기
    return pd.concat(got, axis=1).sort_index()                         # 합치기


def drops(close, cut=0.25, top=6):
    """최근 60거래일 고점보다 cut 이상 떨어진 때를 큰 것부터 겹치지 않게 고른다."""
    s = close.dropna()                                                 # 거래된 날만
    fall = (s / s.rolling(WINDOW, min_periods=1).max() - 1).to_numpy() # 고점 대비 하락률
    free, found = np.ones(len(s), dtype=bool), []                      # 아직 고르지 않은 날, 결과
    while len(found) < top and free.any():                             # 정한 수까지
        i = int(np.where(free, fall, np.inf).argmin())                 # 가장 크게 떨어진 날
        if fall[i] > -cut:                                             # 기준에 못 미치면
            break                                                      # 그만
        begin = s.iloc[max(0, i - WINDOW + 1):i + 1].idxmax()          # 하락 전 고점
        found.append((begin, s.index[i], fall[i] * 100))               # 추가
        free[max(0, i - WINDOW):i + WINDOW + 1] = False                # 같은 하락은 다시 세지 않기
    return pd.DataFrame(found, columns=["고점일", "저점일", "하락률"]).sort_values("저점일").reset_index(drop=True)  # 날짜순


def change(series, begin, end):
    """같은 기간의 등락률(%). 어느 한쪽 가격이 없으면 빈 값."""
    s = series.dropna()                                                # 거래된 날만
    a, b = s[:begin], s[begin:end]                                     # 시작 이전, 기간 안
    return (b.iloc[-1] / a.iloc[-1] - 1) * 100 if len(a) and len(b) else np.nan  # 등락률


def together(stock, market, industry):
    """무엇과 함께 떨어졌는지 나눈다. 원인을 확정하는 것이 아니라 먼저 볼 곳을 알려 준다."""
    if market <= stock / 2:                                            # 시장이 하락 폭의 절반 이상 떨어졌으면
        return "시장 전체와 함께 하락"                                 # 시장
    if industry <= stock / 2:                                          # 업종이 절반 이상 떨어졌으면
        return "업종과 함께 하락"                                      # 업종
    return "이 회사가 유독 크게 하락"                                  # 회사


def disclosures(corp, begin, end):
    """하락 전후 일주일까지의 공시. 중요한 낱말이 있는 것을 먼저 보여 준다."""
    rows = []                                                          # 결과
    for page in range(1, 6):                                           # 최대 500건
        d = dart.call("list.json", corp_code=corp, page_count="100", page_no=str(page),
                      bgn_de=f"{begin - pd.Timedelta(days=7):%Y%m%d}", end_de=f"{end + pd.Timedelta(days=7):%Y%m%d}").json()  # 받기
        if d.get("status") not in ("000", "013"):                      # 오류이면
            raise RuntimeError(f"OpenDART 오류 {d.get('status')}: {d.get('message')}")  # 이유 알리기
        for i in d.get("list", []):                                    # 공시마다
            title = re.sub(r"\s+", " ", i["report_nm"]).strip()        # 제목 다듬기
            if not NOISE.search(title):                                # 일상적인 것은 빼고
                rows.append([pd.to_datetime(i["rcept_dt"]), title, bool(KEY.search(title)),
                             "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=" + i["rcept_no"]])  # 추가
        if page >= int(d.get("total_page") or 1):                      # 마지막이면
            break                                                      # 그만
    t = pd.DataFrame(rows, columns=["날짜", "공시", "주요", "링크"])    # 표
    return t.drop_duplicates(["날짜", "공시"]).sort_values(["주요", "날짜"], ascending=[False, True]).reset_index(drop=True)  # 중요한 것부터
