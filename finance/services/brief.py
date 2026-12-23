"""조사 전에 알아야 할 내용을 짧게 줄인다. AI를 쓰지 않고, 사라거나 팔라고 권하지 않는다."""
import re                                                 # 글자 규칙을 다루는 도구
import numpy as np                                        # 숫자 계산 도구
import pandas as pd                                       # 표를 다루는 도구
from . import dart, risk                                  # 직접 만든 파일들

VIEW = "https://dart.fss.or.kr/dsaf001/main.do?rcpNo="    # 원문 주소
EVENTS = {                                                # 최근 1년 공시에서 볼 일 → 제목에 있는 낱말(심각한 것부터)
    "파산·회생·부도": r"파산|회생|부도|공동관리", "상장폐지·거래정지": r"상장폐지|거래정지|관리종목|상장적격성",
    "횡령·배임": r"횡령|배임", "감사의견": r"감사의견|의견거절", "불성실공시": r"불성실", "영업·생산 중단": r"영업정지|생산중단",
    "소송": r"소송", "최대주주 변경": r"최대주주 ?변경(?! ?을 ?수반하는 ?주식 ?담보)", "최대주주 주식 담보": r"주식 ?담보", "감자": r"감자", "유상증자": r"유상증자", "전환사채 등": r"전환사채|신주인수권부사채|교환사채",
}
THEMES = {                                                # 한 줄로 묶을 주제 → 신호(중요한 것부터)
    "재무제표 신뢰도": ("감사의견", "감사·내부통제"), "상장 유지와 거래정지": ("멈춘 주가", "상장폐지·거래정지", "거래정지·상장"),
    "빚 상환 능력": ("자본잠식", "계속기업", "파산·회생·부도", "빚 상환", "단기 자금"), "본업의 수익": ("적자", "영업·생산 중단"),
    "주식 수 증가(지분 희석)": ("새 주식", "유상증자", "전환사채 등", "감자"), "법적 문제": ("횡령·배임", "소송·파산·압류", "소송", "불성실공시"),
    "최대주주 변화": ("최대주주 변경", "최대주주 주식 담보"),
}
WHY = {                                                   # 주제마다 왜 주가에 중요한지
    "재무제표 신뢰도": "회계사가 재무제표를 믿기 어렵다고 하면 모든 숫자를 의심해야 하고, 상장폐지 사유가 될 수 있습니다.",
    "상장 유지와 거래정지": "거래가 정지되면 주식을 팔 수 없고, 상장폐지로 이어지면 정리매매 때 큰 손실이 나기 쉽습니다.",
    "빚 상환 능력": "빚을 제때 갚지 못하면 회생·파산으로 이어질 수 있고, 그때 주주는 가장 마지막에 돈을 돌려받습니다.",
    "본업의 수익": "본업에서 돈을 벌지 못하면 빚을 내거나 새 주식을 찍어 돈을 마련해야 하는 경우가 많습니다.",
    "주식 수 증가(지분 희석)": "주식이 늘면 같은 이익을 더 많은 주식이 나눠 가져 1주의 가치가 낮아질 수 있습니다.",
    "법적 문제": "횡령·소송은 회사 돈이 빠져나가거나 거래정지로 이어질 수 있습니다.",
    "최대주주 변화": "회사의 주인이 바뀌면 경영진과 사업 방향이 함께 바뀌는 경우가 많습니다.",
}
ALWAYS = ("계속기업", "빚 상환", "횡령·배임", "감사·내부통제")  # 작년에도 있던 문장이라도 알릴 주제
SURE = {                                                  # 요약에는 분명한 문장만 쓴다. 주제 → 꼭 있어야 할 표현
    "계속기업": r"계속기업", "빚 상환": r"상실|위반|미준수|연체|유예|못하|못했", "횡령·배임": r"공소|기소|고소|고발|판결|선고|혐의|유죄|경고|발생하였|발생했",
    "감사·내부통제": r"의견 ?거절|한정 ?의견|부적정|비적정|취약점", "소송·파산·압류": r"지급명령|신청|개시|가압류|압류|피고|피소", "거래정지·상장": r"정지|지정|폐지|심사",
}
VAGUE = re.compile(r"예방|적발|교육|대손|회수가 불투명|차주|매각예정|소송의 내용|재작성")  # 회사의 문제가 아닐 때가 많은 표현
ASK = {                                                   # 신호 → 직접 확인할 질문
    "감사의견": "감사인이 그런 의견을 낸 이유는 무엇이고, 지금은 해결됐나?",
    "계속기업": "앞으로 1년 안에 갚을 돈을 어떻게 마련하나? 계획이 구체적인가?",
    "멈춘 주가": "거래정지 상태인가? 그렇다면 언제, 어떤 조건으로 풀리나?",
    "파산·회생·부도": "파산·회생 신청의 이유와 현재 결과는 무엇인가?",
    "상장폐지·거래정지": "상장이 유지되나? 거래소의 다음 결정은 언제인가?",
    "횡령·배임": "횡령·배임의 금액과 재판 결과, 되찾은 돈은 얼마인가?",
    "빚 상환": "어떤 빚의 약속을 못 지켰고, 바로 갚아야 하는 돈은 얼마인가?",
    "적자": "적자의 이유가 일시적인가, 주력 사업의 문제인가?",
    "새 주식": "조달한 돈을 어디에 썼고, 앞으로 더 나올 주식이 있나?",
    "자본잠식": "부족한 자본을 어떻게 채울 계획인가?",
    "단기 자금": "1년 안에 갚을 빚을 갚을 현금이 있나?",
}
USUAL = ["매출을 가장 많이 내는 제품은 무엇이고, 그 비중은 늘고 있나?", "경쟁 회사보다 이익률이 높거나 낮은 이유는 무엇인가?",
         "앞으로 큰돈이 들어갈 투자나 갚을 빚이 있나?"]     # 신호가 적을 때 채울 질문


def won(x):
    """금액을 '1.2조 원', '345억 원'처럼 짧게 쓴다."""
    if pd.isna(x):                                                     # 없으면
        return "자료 없음"                                             # 그대로 알리기
    if abs(x) >= 1e12:                                                 # 1조 이상
        return f"{x / 1e12:,.1f}조 원"                                 # 조 단위
    return f"{x / 1e8:,.0f}억 원" if abs(x) >= 1e9 else f"{x / 1e8:,.1f}억 원"  # 억 단위


def short(text, n=90):
    """표의 칸막이를 없애고 n글자까지만 남긴다."""
    text = " · ".join(p for p in (p.strip() for p in text.split("|")) if p not in ("", "-"))  # 빈칸 빼기
    return text if len(text) <= n else text[:n].rstrip() + "…"         # 길면 줄이기


def ask(path, corp, year):
    """사업보고서의 주요 항목을 받는다. 없으면 빈 목록."""
    d = dart.call(path + ".json", corp_code=corp, bsns_year=str(year), reprt_code="11011").json()  # 받기
    if d.get("status") not in ("000", "013"):                          # 013은 '자료 없음'
        raise RuntimeError(f"OpenDART 오류 {d.get('status')}: {d.get('message')}")  # 이유 알리기
    return d.get("list", [])                                           # 항목들


def facts(corp, year):
    """한 해 사업보고서의 요약 자료를 차례로 받는다."""
    keys = {"주주": "hyslrSttus", "배당": "alotMatter", "감사": "accnutAdtorNmNdAdtOpinion", "발행": "irdsSttus", "주식수": "stockTotqySttus"}  # 받을 것
    got = {k: ask(v, corp, year) for k, v in keys.items()}             # 하나씩 받기
    d = dart.call("fnlttMultiAcnt.json", corp_code=corp, bsns_year=str(year), reprt_code="11011").json().get("list", [])  # 3년 실적
    got["실적"] = [i for i in d if i["fs_div"] == "CFS"] or d          # 연결 우선
    return got                                                         # 돌려주기


def clear(words):
    """확인할 문장 가운데 요약에 써도 될 만큼 분명한 것만 남긴다."""
    ok = [bool(re.search(SURE[k], s)) and not VAGUE.search(s) and not ("|" in s and k in ("빚 상환", "소송·파산·압류", "거래정지·상장"))
          for k, s in zip(words["주제"], words["올해 문장"])]           # 표의 행은 제목인 경우가 많아 일부 주제에서 빼기
    return words[pd.Series(ok, index=words.index, dtype=bool)]         # 분명한 것


def results(items, year):
    """매출·영업이익·순이익의 3년 표."""
    rows = {}                                                          # 항목 → 연도별 금액
    for i in items:                                                    # 항목마다
        name = risk.NAMES.get(re.sub(r"\s", "", i["account_nm"]))      # 짧은 이름
        if name in ("매출", "영업이익", "순이익") and name not in rows: # 필요한 것만
            rows[name] = [dart.to_number(i.get(k)) for k in ("bfefrmtrm_amount", "frmtrm_amount", "thstrm_amount")]  # 재작년, 작년, 올해
    return pd.DataFrame(rows, index=[year - 2, year - 1, year]).T.reindex(["매출", "영업이익", "순이익"]).dropna(how="all")  # 표


def opinion(items, found):
    """가장 최근 감사의견. 요약 자료가 비었으면 감사보고서 본문에서 읽은 것을 쓴다."""
    said = [i["adt_opinion"].strip() for i in items if (i.get("adt_opinion") or "-").strip() != "-"
            and ("당기" in i["bsns_year"] or not any("당기" in x["bsns_year"] for x in items))]  # 올해 의견들
    bad = [s for s in said if re.search(r"거절|한정|부적정", s)]        # 적정이 아닌 것
    return (bad or said or [found])[0]                                 # 나쁜 것 먼저


def owner(items):
    """최대주주 이름과 특별관계자를 합친 지분율."""
    items = [i for i in items if re.search(r"보통|의결권 ?있는", i.get("stock_knd") or "")]  # 투표할 수 있는 주식만
    rate = lambda i: dart.to_number(re.sub(r"[^\d.]", "", i.get("trmend_posesn_stock_qota_rt") or ""))  # 연말 지분율
    who = [i for i in items if i["nm"].strip() not in ("계", "합계", "총계")]  # 사람이나 회사
    main = next((i for i in who if re.match(r"(최대주주)?\s*\(?본인|최대주주$", (i.get("relate") or "").strip())), None)  # 본인
    total = next((rate(i) for i in items if i["nm"].strip() in ("계", "합계", "총계")), np.nan)  # 합계
    return (re.sub(r"\s+", " ", main["nm"]) if main else None), total  # 돌려주기


def issued(items, totals, year):
    """최근 3년 동안 새로 나온 주식. (횟수, 지금 주식의 몇 %인지)"""
    rows, odd = [], False                                              # 결과, 비율을 내기 어려운지
    for i in items:                                                    # 변동마다
        day = pd.to_datetime(re.sub(r"\D", "", i.get("isu_dcrs_de") or ""), format="%Y%m%d", errors="coerce")  # 날짜
        if pd.isna(day) or day.year <= year - 3:                       # 오래됐거나 날짜가 없으면
            continue                                                   # 넘어가기
        kind = i.get("isu_dcrs_stle") or ""                            # 방법
        odd |= bool(re.search(r"감자|병합|분할|무상증자", kind))    # 주식 수의 기준이 바뀌는 일
        if re.search(r"유상증자|전환|행사", kind):                      # 새 주식이 나온 일
            rows.append(dart.to_number(i.get("isu_dcrs_qy")))          # 주식 수
    now = next((dart.to_number(i.get("istc_totqy")) for i in totals if (i.get("se") or "").strip() == "합계"), np.nan)  # 지금 주식 수
    return len(rows), np.nan if odd or not now > 0 else np.nansum(rows) / now * 100  # 비율


def dividend(items):
    """최근 3년의 보통주 1주당 현금배당금. 오래된 것부터."""
    row = next((i for i in items if "주당" in i["se"] and "현금배당금" in re.sub(r"\s", "", i["se"]) and "우선" not in (i.get("stock_knd") or "")), None)  # 보통주
    return [dart.to_number(row.get(k)) for k in ("lwfr", "frmtrm", "thstrm")] if row else []  # 3년


def events(news):
    """최근 1년 공시를 종류별로 묶는다. (종류, 건수, 최근 날짜, 제목, 링크)"""
    out = []                                                           # 결과
    t = news.assign(제목=news["공시"].str.replace(r"^\[.*?\]\s*", "", regex=True))  # '[기재정정]' 빼기
    t = t[~t["제목"].str.contains(r"자회사의|종속회사의|정지해제|중요내용공시|주식 ?병합|주식 ?분할|액면")].sort_values("날짜").drop_duplicates("제목", keep="last")  # 회사 자신의 일만, 잠깐 멈춘 거래정지 빼기, 되풀이된 제목은 한 번
    for kind, word in EVENTS.items():                                  # 종류마다
        hit = t[t["제목"].str.contains(word)]                          # 맞는 공시
        if len(hit):                                                   # 있으면
            r = hit.iloc[-1]                                           # 가장 최근
            out.append((kind, len(hit), r["날짜"], r["제목"], r["링크"]))  # 추가
    return out                                                         # 묶음


def frozen(close):
    """마지막 종가가 며칠째 그대로인지."""
    s = close.dropna().to_numpy()                                      # 거래일 종가
    moved = np.flatnonzero(s != s[-1]) if len(s) else []               # 값이 달랐던 날
    return len(s) - 1 - moved[-1] if len(moved) else 0                 # 그 뒤로 지난 날


def make(got, year, found, words, link, news, close, row, financial):
    """모은 자료를 짧은 문장으로 바꾼다. 신호는 (종류, 짧은 글, 자세한 글, 링크)."""
    signs, lines = [], []                                              # 먼저 확인할 것, 기본 정보
    said = opinion(got["감사"], found)                                 # 감사의견
    if said and re.search(r"거절|한정|부적정", said):                   # 적정이 아니면
        signs.append(("감사의견", f"{year}년 감사의견 **{said}**", f"{year}년 감사의견이 **{said}**입니다. 재무제표 숫자를 그대로 믿기 어렵습니다.", link))  # 알리기
    n = frozen(close)                                                  # 멈춘 날 수
    if n >= 10:                                                        # 2주 넘게 그대로면
        signs.append(("멈춘 주가", f"주가가 **{n}거래일째 그대로**", f"주가가 **{n}거래일째 그대로**입니다. 거래정지인지 확인하세요.", None))  # 알리기
    for kind, t in clear(words).groupby("주제", sort=False):                  # 보고서 문장의 주제마다
        fresh = t[t["상태"] != "작년에도 있음"]                         # 새로 나오거나 바뀐 것
        if kind in ALWAYS or len(fresh):                               # 알릴 것이면
            r = (fresh if len(fresh) else t).iloc[0]                   # 대표 문장
            note = f"문장 {len(t)}개" + (f", 그중 {len(fresh)}개는 새로 나오거나 바뀜" if len(fresh) else ", 작년에도 있던 내용")  # 개수
            signs.append((kind, f"보고서에 {kind} 관련 문장 {len(t)}개" + (f"({len(fresh)}개는 새로 나오거나 바뀜)" if len(fresh) else "(작년에도 있음)"), f"보고서에 **{kind}** 관련 내용이 있습니다({note}): “{short(r['올해 문장'])}”", link))  # 알리기
    for kind, count, day, title, url in events(news):                  # 최근 공시마다
        signs.append((kind, f"{kind} 공시 {count}건(최근: {short(title, 28)})", f"최근 1년 **{kind}** 공시 {count}건. 최근: {short(title, 45)} ({day:%Y-%m-%d})", url))  # 알리기
    t = results(got["실적"], year)                                     # 3년 실적
    losing = "영업이익" if "영업이익" in t.index else "순이익"          # 적자를 볼 항목
    now = ", 올해는 지금까지 흑자" if row[losing] > 0 else ""           # 올해 상황도 함께
    if losing in t.index and (t.loc[losing] < 0).all():                # 3년 모두 적자면
        signs.append(("적자", f"**3년 연속 {losing} 적자**{now}", f"**3년 연속 {losing} 적자**입니다({year - 2}~{year}년{now}).", link))  # 알리기
    if not financial and row["자본"] <= 0:                             # 빚이 자산보다 많으면
        signs.append(("자본잠식", "빚이 자산보다 많음(**자본잠식**)", "빚이 자산보다 많습니다(**자본잠식**).", None))  # 알리기
    if not financial and row["유동비율"] < 100:                        # 단기 자금이 모자라면
        signs.append(("단기 자금", f"1년 안에 갚을 빚 100원당 쓸 수 있는 자산 **{row['유동비율']:.0f}원**", f"1년 안에 갚을 빚 100원당 1년 안에 현금이 될 자산이 **{row['유동비율']:.0f}원**입니다.", None))  # 알리기
    count, share = issued(got["발행"], got["주식수"], year)            # 새 주식
    if share >= 10 or (np.isnan(share) and count >= 3):                # 10% 넘게 늘었거나, 비율은 모르지만 여러 번이면
        extra = "" if np.isnan(share) else f"(지금 주식의 **{share:.0f}%**)"  # 비율
        signs.append(("새 주식", f"3년간 새 주식 {count}번 발행{extra}", f"최근 3년 유상증자·전환 등으로 새 주식이 **{count}번**{extra} 나왔습니다. 기존 주주의 몫이 줄 수 있습니다.", link))  # 알리기

    if not np.isnan(row["매출"]):                                      # 올해 실적이 있으면
        grow = "" if np.isnan(row["매출증가율"]) else f"(1년 전보다 {row['매출증가율']:+.1f}%)"  # 증가율
        lines.append(("올해 실적", f"매출 {won(row['매출'])}{grow}, 영업이익 {won(row['영업이익'])}"))  # 추가
    name, total = owner(got["주주"])                                   # 최대주주
    if name or not np.isnan(total):                                    # 있으면
        lines.append(("최대주주", (name or "이름은 원문 확인") + ("" if np.isnan(total) else f", 관계자 포함 {total:.1f}%")))  # 추가
    paid = dividend(got["배당"])                                       # 배당
    if paid:                                                           # 있으면
        lines.append(("1주당 배당", "최근 3년 없음" if not np.nansum(paid) else " → ".join("없음" if not p > 0 else f"{p:,.0f}원" for p in paid) + f" ({year - 2}~{year}년)"))  # 추가
    if said:                                                           # 감사의견이 있으면
        lines.append(("감사의견", f"{said} ({year}년)"))               # 추가
    s = close.dropna()                                                 # 1년 주가
    if len(s) > 200:                                                   # 1년치가 있으면
        lines.append(("최근 1년 주가", f"{(s.iloc[-1] / s.iloc[0] - 1) * 100:+.1f}%"))  # 추가
    groups = []                                                        # 주제로 묶은 줄
    for theme, inside in THEMES.items():                               # 주제마다
        hit = sorted((s for s in signs if s[0] in inside), key=lambda s: inside.index(s[0]))  # 맞는 신호
        if hit:                                                        # 있으면
            groups.append((theme, [s[1] for s in hit], [s[2:] for s in hit]))  # (주제, 짧은 글들, 근거들)
    kinds = {s[0] for s in signs}                                   # 나온 신호
    questions = [q for k, q in ASK.items() if k in kinds][:4]          # 신호에 맞는 질문
    return {"신호": groups, "기본": lines, "실적": t, "질문": (questions + USUAL)[:max(3, len(questions))]}  # 모아서
