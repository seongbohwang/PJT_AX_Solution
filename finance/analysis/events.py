"""수집한 원자료로 이벤트별 과거 주가 반응을 계산해 finance/data/event_stats.json에 저장한다.
실행: python -m finance.analysis.events
- 기준: 공시 접수일 전날 종가. 접수일부터 1, 5, 20번째 거래일 종가까지의 수익률에서 같은 기간 시장 지수 수익률을 뺀다.
- 적중률: 2023년까지의 중간값 방향(오름/내림)이 2024년 이후 사례에서 맞은 비율.
- 같은 일이 그 원인이라는 뜻이 아니라, 그 뒤에 이렇게 움직였다는 기록이다."""
import json                                               # 파일을 읽고 쓰는 도구
import re                                                 # 글자 규칙을 다루는 도구
from pathlib import Path                                  # 파일 위치를 다루는 도구
import numpy as np                                        # 숫자 계산 도구
import pandas as pd                                       # 표를 다루는 도구
from finance.services import dart                         # 숫자 바꾸기
from .kinds import EVENTS, earning_kind, filing_kind      # 이벤트 규칙

DATA = Path(__file__).resolve().parents[1] / "data"       # 자료 폴더
RAW = DATA / "raw"                                        # 원자료
SPLIT = pd.Timestamp(2024, 1, 1)                          # 이 날 전으로 방향을 정하고, 뒤로 맞는지 잰다
WINDOWS = (1, 5, 20)                                      # 거래일 수
REPORT = re.compile(r"^(사업|반기|분기)보고서 \((\d{4})\.(\d{2})\)$")  # 처음 낸 정기보고서 제목
CODE = {("사업", 12): "11011", ("반기", 6): "11012", ("분기", 3): "11013", ("분기", 9): "11014"}  # 제목 → 보고서 코드


def read(name):
    """원자료 파일 하나."""
    return json.loads((RAW / name).read_text(encoding="utf-8"))       # 읽기


def filings():
    """모든 공시 목록."""
    rows = [r for f in sorted((RAW / "list").glob("*.json")) for r in json.loads(f.read_text(encoding="utf-8"))]  # 합치기
    t = pd.DataFrame(rows).drop_duplicates("rcept_no")                 # 같은 공시는 한 번
    t["date"] = pd.to_datetime(t["rcept_dt"])                          # 날짜
    return t                                                           # 표


def filing_events(t):
    """주요사항보고서·거래소 공시 제목으로 고른 이벤트."""
    t = t.assign(kind=[filing_kind(re.sub(r"^주요사항보고서\(|\)$", "", n)) or filing_kind(n) for n in t["report_nm"]])  # 이벤트
    return t[t["kind"].notna() & (t["stock_code"].str.strip() != "")][["stock_code", "date", "kind"]]  # 상장사의 이벤트만


def earning_events(t):
    """정기보고서가 처음 나온 날의 누적 영업이익 변화(1년 전 같은 기간과 비교)."""
    found = {}                                                         # (회사, 연도, 보고서) → 제출일
    for r in t.sort_values("date").itertuples():                       # 먼저 낸 것부터
        m = REPORT.match(r.report_nm.strip())                          # 정정본이 아닌 정기보고서
        if m and (m[1], int(m[3])) in CODE:                            # 맞으면
            found.setdefault((r.corp_code, int(m[2]), CODE[(m[1], int(m[3]))]), (r.date, r.stock_code))  # 처음 것만
    rows = []                                                          # 결과
    for f in sorted((RAW / "results").glob("*.json")):                 # 보고서 시기마다
        year, code = f.stem.split("_")                                 # 연도, 보고서 코드
        best = {}                                                      # 회사 → (영업이익 올해, 작년)
        for i in json.loads(f.read_text(encoding="utf-8")):            # 항목마다
            if not i["account_nm"].replace(" ", "").startswith("영업이익"):  # 영업이익만
                continue                                               # 넘어가기
            now = dart.to_number(i.get("thstrm_add_amount") or i.get("thstrm_amount"))  # 올해 누적
            old = dart.to_number(i.get("frmtrm_add_amount") or i.get("frmtrm_amount"))  # 작년 같은 기간
            if i["fs_div"] == "CFS" or i["corp_code"] not in best:     # 연결 우선
                best[i["corp_code"]] = (now, old)                      # 저장
        for corp, (now, old) in best.items():                          # 회사마다
            kind, when = earning_kind(now, old), found.get((corp, int(year), code))  # 이벤트, 제출일
            if kind and when:                                          # 둘 다 있으면
                rows.append([when[1], when[0], "earn_" + kind])        # 추가
    return pd.DataFrame(rows, columns=["stock_code", "date", "kind"])  # 표


def prices():
    """종목코드 → 날짜별 종가."""
    out = {}                                                           # 결과
    for f in (RAW / "prices").glob("*.json"):                          # 종목마다
        d = json.loads(f.read_text(encoding="utf-8"))                  # 읽기
        if d:                                                          # 있으면
            out[f.stem] = pd.Series(d, dtype=float).rename(index=pd.Timestamp).sort_index()  # 시리즈
    return out                                                         # 사전


def reaction(close, index, day):
    """이벤트 하나의 시장 대비 수익률(%). (1일, 5일, 20일, 공시 전 20일)"""
    before = close.index[close.index < day]                            # 공시 전 거래일
    after = close.index[close.index >= day]                            # 공시일부터 거래일
    if len(before) < 21 or len(after) < max(WINDOWS):                  # 앞뒤 자료가 모자라면
        return None                                                    # 빼기
    base = before[-1]                                                  # 기준일
    if base not in index.index:                                        # 지수가 없으면
        return None                                                    # 빼기
    def gap(a, b):                                                     # a→b 시장 대비 수익률
        if a not in index.index or b not in index.index:               # 지수가 없으면
            return np.nan                                              # 빈 값
        return ((close[b] / close[a]) - (index[b] / index[a])) * 100   # 차이
    return [gap(base, after[k - 1]) for k in WINDOWS] + [gap(before[-21], base)]  # 결과


def summary(values):
    """수익률 목록의 요약."""
    v = np.asarray(values, dtype=float)                                # 배열
    v = v[~np.isnan(v)]                                                # 빈 값 빼기
    if not len(v):                                                     # 없으면
        return None                                                    # 빈 것
    up = (v > 0).mean() * 100                                          # 시장보다 오른 비율
    half = 1.96 * np.sqrt(up / 100 * (1 - up / 100) / len(v)) * 100    # 95% 범위의 반
    return {"n": int(len(v)), "up": up, "upLow": max(up - half, 0), "upHigh": min(up + half, 100),
            "median": float(np.median(v)), "mean": float(v.mean()), "p25": float(np.percentile(v, 25)), "p75": float(np.percentile(v, 75))}


def main():
    t = filings()                                                      # 공시 목록
    events = pd.concat([filing_events(t), earning_events(t)], ignore_index=True)  # 이벤트
    listed = pd.DataFrame(read("listed.json"))                         # 상장사(시장 구분)
    market = dict(zip(listed["종목코드"], listed["시장"]))              # 종목 → 시장
    close = prices()                                                   # 종가
    index = {"유가": close.pop("KOSPI"), "코스닥": close.pop("KOSDAQ")}  # 지수
    rows = []                                                          # 이벤트별 반응
    for e in events.drop_duplicates(["stock_code", "date", "kind"]).itertuples():  # 이벤트마다
        code = e.stock_code.strip()                                    # 종목코드
        if code not in close or market.get(code) not in index:         # 주가나 지수가 없으면
            continue                                                   # 빼기
        r = reaction(close[code], index[market[code]], e.date)         # 반응
        if r:                                                          # 계산됐으면
            rows.append([code, e.date, e.kind, *r])                    # 추가
    r = pd.DataFrame(rows, columns=["code", "date", "kind", "d1", "d5", "d20", "pre"])  # 표
    out = {}                                                           # 결과
    for kind, g in r.groupby("kind"):                                  # 이벤트마다
        s = summary(g["d20"])                                          # 20일 요약
        if not s:                                                      # 없으면
            continue                                                   # 넘어가기
        early, late = g[g["date"] < SPLIT], g[g["date"] >= SPLIT]      # 앞 시기, 뒤 시기
        hit = None                                                     # 적중률
        if len(early) >= 30 and len(late) >= 10:                       # 둘 다 충분하면
            sign = np.sign(early["d20"].median())                      # 앞 시기 방향
            hit = {"rate": float((np.sign(late["d20"].dropna()) == sign).mean() * 100), "n": int(late["d20"].notna().sum()),
                   "direction": "up" if sign > 0 else "down"}          # 뒤 시기에서 맞은 비율
        out[kind] = {**s, "d1": summary(g["d1"]), "d5": summary(g["d5"]), "pre": float(g["pre"].median()),
                     "from": f"{g['date'].min():%Y-%m}", "to": f"{g['date'].max():%Y-%m}", "hit": hit, "name": EVENTS.get(kind, {}).get("ko")}  # 저장
    (DATA / "event_stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")  # 파일로
    r.to_pickle(RAW / "reactions.pkl")                                 # 검토용 전체 표
    for k, s in sorted(out.items(), key=lambda x: -x[1]["n"]):         # 요약 출력
        h = s["hit"]                                                   # 적중률
        print(f"{s['name'] or k:22} {s['n']:6}건  20일 오른 비율 {s['up']:5.1f}% ({s['upLow']:.0f}~{s['upHigh']:.0f})  중간값 {s['median']:+6.2f}%  "
              f"공시 전 {s['pre']:+6.2f}%  적중률 {'-' if not h else str(round(h['rate'], 1)) + '% (' + str(h['n']) + '건)'}")  # 한 줄


if __name__ == "__main__":
    main()                                                             # 실행
