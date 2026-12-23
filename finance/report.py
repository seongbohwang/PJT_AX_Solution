"""한 회사의 사업보고서·공시·재무를 모아 초보자용 해설과 과거 주가 반응을 붙인다. 사라·팔라고 권하지 않는다."""
import json                                               # 저장한 통계를 읽는 도구
import re                                                 # 글자 규칙을 다루는 도구
import threading                                          # 같은 계산을 동시에 하지 않게 하는 도구
import time                                               # 기억해 둔 결과의 나이를 재는 도구
from pathlib import Path                                  # 파일 위치를 다루는 도구
import numpy as np                                        # 숫자 계산 도구
import pandas as pd                                       # 표를 다루는 도구
from .services import brief, dart, risk, sections, wording  # 분석 도구
from .analysis.kinds import EVENTS, earning_kind, filing_kind  # 이벤트 이름과 나누는 규칙

DATA = Path(__file__).resolve().parent / "data"           # 자료 폴더
DAY = 86400                                               # 하루(초)
WHERE = {"실적": "경영진단", "수익성": "매출", "재무 안정성": "유동성", "신뢰도": "감사", "주주 몫의 변화": "자금조달",
         "주주 환원": "배당", "지배구조": "주주", "사업 변화": "투자자 보호"}  # 영역 → 사업보고서에서 확인할 곳
MONTH = {"11013": "03", "11012": "06", "11014": "09", "11011": "12"}  # 보고서 코드 → 기준 월
KIND = {"11013": "분기", "11012": "반기", "11014": "분기", "11011": "사업"}  # 보고서 코드 → 이름
_memo, _lock = {}, threading.Lock()                       # 기억해 둔 결과, 잠금


def remember(key, seconds, make):
    """같은 요청은 정한 시간 동안 다시 계산하지 않는다."""
    with _lock:                                                        # 한 번에 하나씩 확인
        hit = _memo.get(key)                                           # 기억한 것
        if hit and time.time() - hit[0] < seconds:                     # 아직 새것이면
            return hit[1]                                              # 그대로
    value = make()                                                     # 새로 계산
    with _lock:                                                        # 저장
        _memo[key] = (time.time(), value)                              # 기억
    return value                                                       # 돌려주기


def listed():
    """상장사 목록. 수집기가 하루 안에 받아 둔 것이 있으면 그것을 쓴다."""
    def make():                                                        # 새로 만들 때
        saved = DATA / "raw" / "listed.json"                           # 수집기가 받아 둔 파일
        if saved.exists() and time.time() - saved.stat().st_mtime < DAY:  # 하루 안이면
            return pd.DataFrame(json.loads(saved.read_text(encoding="utf-8")))  # 읽기
        return risk.listed_table()                                     # 없으면 받기
    return remember("listed", DAY, make)                               # 하루 동안 기억


def stats():
    """과거 주가 반응 통계(analysis/events.py가 만든 파일). 없으면 빈 것."""
    path = DATA / "event_stats.json"                                   # 통계 파일
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}  # 읽기


def search(query):
    """이름이나 종목코드 일부로 최대 8곳을 찾는다."""
    want = dart.clean_name(query)                                      # 비교하기 쉬운 이름
    if not want:                                                       # 비었으면
        return []                                                      # 없음
    t = listed()                                                       # 상장사
    names = t["정식명"].map(dart.clean_name)                           # 비교용 이름
    hit = t[names.str.contains(want, regex=False) | t["종목코드"].str.startswith(want)].copy()  # 이름이나 코드가 맞는 것
    hit["순서"] = [(dart.clean_name(n) != want, len(n)) for n in hit["정식명"]]  # 정확히 같은 이름, 짧은 이름 먼저
    return [{"name": r.정식명, "code": r.종목코드, "market": r.시장, "industry": r.업종}
            for r in hit.sort_values("순서").head(8).itertuples()]     # 후보


def plain(x):
    """JSON으로 보낼 수 있게 바꾼다."""
    if isinstance(x, dict):                                            # 사전
        return {str(k): plain(v) for k, v in x.items()}                # 안쪽도
    if isinstance(x, (list, tuple)):                                   # 목록
        return [plain(v) for v in x]                                   # 안쪽도
    if isinstance(x, (pd.Timestamp,)):                                 # 날짜
        return f"{x:%Y-%m-%d}"                                         # 글자로
    if isinstance(x, (np.integer,)):                                   # 정수
        return int(x)                                                  # 파이썬 정수
    if isinstance(x, (float, np.floating)):                            # 실수
        return None if np.isnan(x) else float(x)                       # 빈 값은 null
    return x                                                           # 그대로


def earnings(corp):
    """가장 최근 실적 보고서의 누적 영업이익·매출과 1년 전 같은 기간. (보고서 이름, 값)"""
    period = risk.period_on(pd.Timestamp.now())                        # 최근 보고서
    for _ in range(4):                                                 # 없으면 앞 보고서로
        d = dart.call("fnlttMultiAcnt.json", corp_code=corp, bsns_year=str(period[0]), reprt_code=period[1]).json()  # 받기
        items = d.get("list", [])                                      # 항목
        items = [i for i in items if i["fs_div"] == "CFS"] or items    # 연결 우선
        got = {}                                                       # 계정 → (올해, 작년)
        for i in items:                                                # 항목마다
            name = i["account_nm"].replace(" ", "")                    # 이름
            key = "매출" if name == "매출액" else "영업이익" if name.startswith("영업이익") else None  # 쓰는 계정
            if key and key not in got:                                 # 처음 나온 것만
                now = dart.to_number(i.get("thstrm_add_amount")) if i.get("thstrm_add_amount") else dart.to_number(i.get("thstrm_amount"))  # 올해 누적
                old = dart.to_number(i.get("frmtrm_add_amount")) if i.get("frmtrm_add_amount") else dart.to_number(i.get("frmtrm_amount"))  # 작년 같은 기간
                got[key] = (now, old)                                  # 저장
        if "영업이익" in got:                                          # 찾았으면
            return period, got                                         # 돌려주기
        period = risk.before(period)                                   # 앞 보고서로
    return None, {}                                                    # 못 찾음


def move(close, index, day):
    """이 회사 주가가 그날 뒤로 시장보다 얼마나 더 움직였나(%). 아직 지나지 않은 기간은 null."""
    before, after = close.index[close.index < day], close.index[close.index >= day]  # 그날 전, 그날부터
    if not len(before) or not len(after) or before[-1] not in index.index:  # 자료가 없으면
        return None                                                    # 없음
    base, out = before[-1], {"date": f"{pd.Timestamp(day):%Y-%m-%d}"}  # 기준일(전날 종가), 결과
    for k in (1, 5, 20):                                               # 1, 5, 20거래일 뒤
        end = after[k - 1] if len(after) >= k else None                # 그날
        out[f"d{k}"] = None if end is None or end not in index.index else round(
            ((close[end] / close[base]) - (index[end] / index[base])) * 100, 1)  # 시장 대비
        out[f"raw{k}"] = None if end is None else round((close[end] / close[base] - 1) * 100, 1)  # 주가 자체
    start = before[-21] if len(before) >= 21 else None                 # 공시 전 20거래일의 시작
    out["rawPre"] = None if start is None else round((close[base] / close[start] - 1) * 100, 1)  # 공시 전 주가
    out["dPre"] = None if start is None or start not in index.index else round(
        ((close[base] / close[start]) - (index[base] / index[start])) * 100, 1)  # 공시 전 시장 대비
    return out                                                         # 결과


def filed_on(news, period):
    """그 실적 보고서를 처음 낸 날. 최근 1년 공시에서 찾는다."""
    if period is None or not len(news):                                # 모르면
        return None                                                    # 없음
    title = f"{KIND[period[1]]}보고서 ({period[0]}.{MONTH[period[1]]})"  # 정정본이 아닌 제목
    hit = news[news["공시"] == title]                                  # 맞는 공시
    return hit["날짜"].min() if len(hit) else None                    # 처음 낸 날


def items_of(corp, b, row, news, got_earn, period, link, close, index, guide, report_day=None):
    """여덟 가지 영역의 핵심 항목. 영역마다 상태, 한 줄, 뜻, 이 회사의 주가 반응, 다른 회사들의 과거 반응, 확인할 곳."""
    out, table = [], stats()                                           # 결과, 과거 반응 통계
    label = risk.label(period) if period else ""                       # 보고서 이름
    earn_day = filed_on(news, period)                                  # 실적 보고서를 낸 날(수익성·재무 안정성도 같은 보고서)
    def add(area, level, line, detail="", url=None, event=None, day=None):  # 한 항목 추가
        out.append({"area": area, "level": level, "line": line, "detail": detail, "url": url,
                    "event": event, "eventName": EVENTS.get(event, {}).get("ko"), "stats": table.get(event),  # 과거 반응
                    "mine": move(close, index, day) if day is not None and len(close) and len(index) else None,  # 이 회사 반응
                    "check": guide.get(WHERE[area])})                  # 사업보고서에서 확인할 곳
    now, old = got_earn.get("영업이익", (np.nan, np.nan))              # 영업이익
    kind = earning_kind(now, old)                                      # 실적 이벤트
    if not np.isnan(now):                                              # 실적이 있으면
        change = "" if not old or np.isnan(old) or old <= 0 or now <= 0 else f", 1년 전보다 {(now / old - 1) * 100:+.0f}%"  # 증감률
        words = {"흑자전환": "흑자로 돌아섰습니다", "적자전환": "적자로 돌아섰습니다", "적자지속": "적자가 이어지고 있습니다",
                 "크게증가": "크게 늘었습니다", "크게감소": "크게 줄었습니다", "비슷": "1년 전과 비슷합니다"}  # 쉬운 말
        add("실적", {"흑자전환": "good", "크게증가": "good", "적자전환": "alert", "크게감소": "caution", "적자지속": "caution"}.get(kind, "neutral"),
            f"영업이익이 {words.get(kind, '바뀌었습니다')} ({label} {brief.won(now)}{change})",
            "영업이익은 회사가 본업으로 번 돈입니다. 시장은 영업이익이 예상보다 크게 바뀔 때 가장 민감하게 반응합니다.", link, kind and "earn_" + kind, earn_day)
    sales = got_earn.get("매출", (np.nan, np.nan))                     # 매출
    if not np.isnan(now) and sales[0] and sales[0] > 0 and sales[1] and sales[1] > 0 and not np.isnan(old):  # 이익률을 낼 수 있으면
        a, p = now / sales[0] * 100, old / sales[1] * 100              # 올해, 작년 이익률
        add("수익성", "caution" if a < 0 or a < p - 1 else "good" if a > p + 1 else "neutral",               # 적자면 나아져도 주의
            f"영업이익률 {a:.1f}% (1년 전 {p:.1f}%)", "매출 100원을 팔아 본업으로 남긴 돈입니다. 같은 매출이라도 이익률이 높아지면 이익이 더 빨리 늘어납니다.", day=earn_day)  # 이익률
    if not np.isnan(row["부채비율"]) or row["자본"] <= 0:              # 재무 안정성
        broke = row["자본"] <= 0                                       # 자본잠식
        add("재무 안정성", "alert" if broke or row["유동비율"] < 100 else "caution" if row["부채비율"] > 200 else "good",
            "빚이 자산보다 많습니다(자본잠식)" if broke else f"부채비율 {row['부채비율']:.0f}%, 유동비율 {row['유동비율']:.0f}%",
            "부채비율은 자기 돈 대비 빚, 유동비율은 1년 안에 갚을 빚 대비 1년 안에 쓸 수 있는 자산입니다. 보통 부채비율 200% 이하, 유동비율 100% 이상이면 무난하다고 봅니다.", day=earn_day)
    groups = {"주주 몫의 변화": ("rights_offering", "cb", "bw", "bonus_issue", "capital_reduction"), "주주 환원": ("buyback",),
              "지배구조": ("owner_change",), "사업 변화": ("supply_contract", "suspension", "lawsuit")}  # 공시로 보는 영역
    for area, keys in groups.items():                                  # 영역마다
        for key in keys:                                               # 이벤트마다
            hit = news[[filing_kind(re.sub(r"^\[.*?\]\s*", "", t)) == key for t in news["공시"]]] if len(news) else news  # 최근 1년 공시(정정본 포함)
            hit = hit.assign(제목=hit["공시"].str.replace(r"^\[.*?\]\s*", "", regex=True)).sort_values("날짜").drop_duplicates("제목", keep="last") if len(hit) else hit  # 같은 공시의 정정본은 한 번만
            if len(hit):                                               # 있으면
                r = hit.sort_values("날짜").iloc[-1]                   # 가장 최근
                add(area, EVENTS[key]["level"], f"{EVENTS[key]['ko']} 공시 {len(hit)}건 (최근 {r['날짜']:%Y-%m-%d})",
                    EVENTS[key]["help"], r["링크"], key, r["날짜"])    # 추가
    for theme, texts, proofs in b["신호"]:                             # 규칙으로 찾은 신호 중 신뢰도 관련
        if theme == "재무제표 신뢰도":                                     # 감사·내부통제
            add("신뢰도", "alert", re.sub(r"\*\*", "", texts[0]), "회계사(감사인)가 재무제표 숫자를 믿을 수 있다고 했는지 보는 항목입니다.", proofs[0][1], day=report_day)  # 추가
    if not any(i["area"] == "신뢰도" for i in out):                    # 문제가 없으면
        said = next((v for k, v in b["기본"] if k == "감사의견"), None)  # 감사의견
        if said:                                                       # 있으면
            add("신뢰도", "good" if "적정" in said and not re.search(r"부적정|한정|거절", said) else "alert", f"감사의견 {said}",
                "회계사(감사인)가 재무제표 숫자를 믿을 수 있다고 했는지 보는 항목입니다. 적정이 아니면 상장폐지 사유가 될 수 있습니다.", link, day=report_day)  # 추가
    order = ["실적", "수익성", "재무 안정성", "신뢰도", "주주 몫의 변화", "주주 환원", "지배구조", "사업 변화"]  # 보여 줄 순서
    return sorted(out, key=lambda i: order.index(i["area"]))           # 정렬


def build(query):
    """한 회사의 해설 전체."""
    everyone = listed()                                                # 상장사
    corp, name = dart.find_company(query, list(everyone[["고유번호", "정식명", "종목코드"]].itertuples(index=False, name=None)))  # 회사 찾기
    me = everyone[everyone["고유번호"] == corp].iloc[0]                # 내 정보
    today = pd.Timestamp.now().normalize()                             # 오늘
    period = risk.period_on(today)                                     # 최근 보고서
    for _ in range(4):                                                 # 없으면 앞 보고서로
        base = risk.snapshot([corp], period)                           # 이 회사 재무
        if corp in base.index:                                         # 있으면
            break                                                      # 그만
        period = risk.before(period)                                   # 앞으로
    if corp not in base.index:                                         # 그래도 없으면
        raise RuntimeError(f"{name}의 최근 재무제표가 없습니다.")      # 안내
    row = risk.with_cash(base, [corp], period).loc[corp]               # 현금흐름까지
    financial = me["업종"] in risk.FINANCE                             # 금융업인지
    report_day = None                                                  # 최근 사업보고서를 낸 날
    missing, words, about, found, link, lines = [], pd.DataFrame(columns=["상태", "주제", "올해 문장", "작년 문장", "위치"]), "", "", None, []  # 기본값
    year = today.year - (1 if today >= pd.Timestamp(today.year, 4, 5) else 2)  # 최근 사업연도
    try:                                                               # 보고서 본문
        two, words, about, found, lines = wording.check(corp, today)   # 읽기
        year, link, report_day = two[1][0], brief.VIEW + two[1][1], two[1][2]  # 최근 보고서
    except RuntimeError as e:                                          # 못 받으면
        missing.append(f"사업보고서 본문({e})")                         # 알리기
    try:                                                               # 주주·배당 등
        got = brief.facts(corp, year)                                  # 받기
    except RuntimeError as e:                                          # 못 받으면
        got = {k: [] for k in ("주주", "배당", "감사", "발행", "주식수", "실적")}  # 빈 자료
        missing.append(f"주주·배당·감사의견({e})")                       # 알리기
    try:                                                               # 최근 1년 공시
        news = risk.disclosures(corp, today - pd.DateOffset(years=1), today)  # 받기
    except RuntimeError as e:                                          # 못 받으면
        news = pd.DataFrame(columns=["날짜", "공시", "주요", "링크"])   # 빈 표
        missing.append(f"최근 공시({e})")                               # 알리기
    try:                                                               # 주가
        close = risk.prices(me["종목코드"], today - pd.DateOffset(months=15), today)  # 최근 1년과 그 앞 석 달
        index = risk.prices("KOSPI" if me["시장"] == "유가" else "KOSDAQ", today - pd.DateOffset(months=15), today)  # 같은 시장 지수
    except RuntimeError as e:                                          # 못 받으면
        close = index = pd.Series(dtype=float)                         # 빈 줄
        missing.append(f"주가({e})")                                    # 알리기
    year_close = close[close.index >= today - pd.DateOffset(years=1)]  # 최근 1년
    b = brief.make(got, year, found, words, link, news, year_close, row, financial)  # 규칙으로 줄이기
    period_earn, got_earn = earnings(corp)                             # 최근 실적
    guide = sections.guide(lines) if lines else {}                     # 사업보고서에서 확인할 곳
    results = b["실적"]                                                # 3년 실적
    return plain({
        "company": {"name": name, "code": me["종목코드"], "market": me["시장"], "industry": me["업종"], "about": about, "financial": financial},
        "signals": [{"theme": t, "why": brief.WHY.get(t, ""), "texts": x, "proofs": [{"text": p, "url": u} for p, u in pr]} for t, x, pr in b["신호"]],
        "items": items_of(corp, b, row, news, got_earn, period_earn, link, close, index, guide, report_day),
        "guide": [{"key": k, **v} for k, v in guide.items()],
        "basics": [{"label": k, "value": v} for k, v in b["기본"]],
        "results": {"years": [str(y) for y in results.columns],
                    "rows": [{"label": k, "values": [None if np.isnan(v) else float(v) for v in results.loc[k]], "text": [brief.won(v) for v in results.loc[k]]}
                             for k in results.index]},
        "questions": b["질문"],
        "prices": {"dates": [f"{d:%Y-%m-%d}" for d in year_close.index], "close": [float(v) for v in year_close.values]},
        "missing": missing, "asOf": f"{today:%Y-%m-%d}", "report": link,
    })


def report(query):
    """같은 회사는 한 시간 동안 다시 계산하지 않는다."""
    if not query.strip():                                              # 비었으면
        raise RuntimeError("회사 이름을 입력하세요.")                   # 안내
    return remember("report:" + dart.clean_name(query), 3600, lambda: build(query))  # 기억해 두기
