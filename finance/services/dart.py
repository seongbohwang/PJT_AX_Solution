"""OpenDART에서 상장사의 분기 재무제표를 받아 온다. .env에 DART_API_KEY가 있어야 한다."""
import io                                                 # 받은 파일을 메모리에서 여는 도구
import os                                                 # 환경변수를 읽는 도구
import re                                                 # 글자 규칙을 다루는 도구
import time                                               # 호출 간격을 두는 도구
import zipfile                                            # 압축을 푸는 도구
import xml.etree.ElementTree as ET                        # XML을 읽는 도구
import numpy as np                                        # 숫자 계산 도구
import pandas as pd                                       # 표를 다루는 도구
import requests                                           # 인터넷 요청 도구
from pathlib import Path                                  # 파일 위치를 다루는 도구
from dotenv import load_dotenv                            # .env 파일을 읽는 도구

load_dotenv(Path(__file__).resolve().parents[2] / ".env")  # 저장소 맨 위의 .env 불러오기
URL = "https://opendart.fss.or.kr/api/"                   # OpenDART 주소
REPORTS = [("11013", 1), ("11012", 2), ("11014", 3), ("11011", 4)]     # 보고서 코드와 분기
ITEMS = {                                                 # 표준 계정 ID → 우리가 쓸 이름
    "ifrs-full_Revenue": "매출", "ifrs-full_CostOfSales": "매출원가",
    "dart_TotalSellingGeneralAdministrativeExpenses": "판매관리비", "dart_OperatingIncomeLoss": "영업이익",
    "ifrs-full_ProfitLoss": "당기순이익", "ifrs-full_CashFlowsFromUsedInOperatingActivities": "영업현금흐름",
    "ifrs-full_Inventories": "재고자산", "ifrs-full_CurrentTradeReceivables": "매출채권",
    "dart_ShortTermTradeReceivable": "매출채권", "ifrs-full_Assets": "자산총계", "ifrs-full_Liabilities": "부채총계",
}
FLOW = ["매출", "매출원가", "판매관리비", "영업이익", "당기순이익"]       # 기간 동안 쌓이는 손익 항목

NICKNAMES = {                                             # 줄임말·옛 이름 → 종목코드(소문자, 빈칸 없이 적기)
    "삼전": "005930", "하이닉스": "000660", "에스케이하이닉스": "000660", "현대차": "005380",
    "기아차": "000270", "기아자동차": "000270", "네이버": "035420", "포스코": "005490", "포스코홀딩스": "005490",
    "한전": "015760", "한국전력": "015760", "가스공사": "036460", "엘지전자": "066570", "엘지화학": "051910",
    "엔솔": "373220", "lg엔솔": "373220", "엘지에너지솔루션": "373220", "엘지디스플레이": "034220", "lgd": "034220",
    "삼바": "207940", "삼성바이오": "207940", "삼성에스디아이": "006400", "skt": "017670", "에스케이텔레콤": "017670",
    "kt": "030200", "kt&g": "033780", "유플러스": "032640", "lgu+": "032640", "엘지유플러스": "032640",
    "엔씨": "036570", "카뱅": "323410", "sk이노": "096770", "에쓰오일": "010950", "s오일": "010950",
    "한화에어로": "012450", "두산에너빌": "034020", "두산중공업": "034020", "현대중공업": "329180", "대우조선해양": "042660",
    "아모레": "090430", "아시아나": "020560", "기업은행": "024110",
    "국민금융": "105560", "kb금융지주": "105560", "신한금융": "055550", "신한금융지주": "055550",
    "하나금융": "086790", "우리금융": "316140",
}


def call(path, **params):
    """OpenDART를 호출한다. 오류 글에 인증키가 섞이지 않게 한다."""
    key = os.getenv("DART_API_KEY")                                    # 인증키 읽기
    if not key:                                                        # 없으면
        raise RuntimeError(".env 파일에 DART_API_KEY가 없습니다.")      # 안내
    try:                                                               # 인터넷 요청 시도
        r = requests.get(URL + path, params={"crtfc_key": key, **params}, timeout=30)  # 요청 보내기
        r.raise_for_status()                                           # 실패 응답이면 오류로
    except requests.RequestException as e:                             # 연결 문제
        raise RuntimeError(f"OpenDART 연결 실패({type(e).__name__})") from None  # 주소(키 포함)는 숨기기
    return r                                                           # 응답 돌려주기


def clean_name(name):
    """회사명을 비교하기 쉽게 '(주)', '주식회사', 빈칸을 빼고 소문자로 바꾼다."""
    return re.sub(r"\(주\)|㈜|주식회사|\s", "", name or "").lower()      # 표기 차이 없애기


def companies():
    """상장사 전체의 (고유번호, 회사명, 종목코드) 목록을 받는다."""
    raw = call("corpCode.xml").content                                 # 회사 목록(압축 파일) 받기
    if not raw.startswith(b"PK"):                                      # 압축 파일이 아니면
        raise RuntimeError("회사 목록을 받지 못했습니다. 인증키를 확인하세요.")  # 키 문제일 가능성이 큼
    root = ET.fromstring(zipfile.ZipFile(io.BytesIO(raw)).read("CORPCODE.xml"))  # 압축 풀고 읽기
    rows = [[(c.findtext(k) or "").strip() for k in ("corp_code", "corp_name", "stock_code")] for c in root.iter("list")]  # 필요한 칸만
    return [tuple(r) for r in rows if r[2]]                            # 종목코드가 있는 상장사만


def find_company(query, listed=None):
    """기업명으로 8자리 고유번호와 회사명을 찾는다. 같은 이름이 여럿이면 6자리 종목코드로도 찾을 수 있다."""
    want = clean_name(query)                                           # 찾을 이름
    if not want:                                                       # 비었으면
        raise RuntimeError("기업명을 입력하세요.")                      # 안내
    same, similar, nick = [], [], None                                 # 이름이 같은 회사, 이름에 포함된 회사, 줄임말로 찾은 회사
    for found in listed or companies():                                # 상장사마다
        _, name, stock = found                                         # 이름과 종목코드
        if stock.lower() == want:                                      # 종목코드를 넣었으면
            return found[:2]                                           # 바로 돌려주기
        if stock == NICKNAMES.get(want):                               # 등록된 줄임말이면
            nick = found                                               # 기억해 두기
        if clean_name(name) == want:                                   # 이름이 같으면
            same.append(found)                                         # 모으기
        elif want in clean_name(name):                                 # 이름의 일부이면
            similar.append(found)                                      # 후보로 모으기
    if len(same) == 1:                                                 # 딱 하나면
        return same[0][:2]                                             # 고유번호와 이름
    if same:                                                           # 같은 이름이 여럿이면
        raise RuntimeError("같은 이름의 회사가 여럿입니다. 종목코드로 입력하세요: "
                           + ", ".join(f"{n}({s})" for _, n, s in same))  # 코드로 고르게 하기
    if nick:                                                           # 정식 이름이 없고 줄임말이 맞으면
        return nick[:2]                                                # 줄임말의 회사
    if similar:                                                        # 비슷한 이름만 있으면 엉뚱한 회사를 고르지 않게
        similar.sort(key=lambda x: (len(x[1]), x[1]))                  # 짧은(가까운) 이름부터
        more = f" 외 {len(similar) - 10}곳" if len(similar) > 10 else ""  # 너무 많으면 줄이기
        raise RuntimeError(f"'{query}'와 정확히 일치하는 상장사가 없습니다. 이 중에서 찾으시나요? "
                           + ", ".join(n for _, n, _ in similar[:10]) + more)  # 후보 보여 주기
    raise RuntimeError(f"'{query}' 상장사를 찾지 못했습니다. DART에 등록된 정식 회사명이나 종목코드로 입력하세요.")  # 끝까지 없으면


def to_number(x):
    """'1,234' 같은 글자를 숫자로 바꾼다. 빈칸은 빈 값으로 둔다."""
    x = str(x if x is not None else "").replace(",", "").strip()       # 쉼표와 빈칸 제거
    return float(x) if x and x != "-" else np.nan                      # 비었으면 0이 아니라 '없음'


def account_name(it):
    """보고서 항목이 우리가 쓰는 계정이면 그 이름을 돌려준다."""
    code = re.sub(r"^ifrs_", "ifrs-full_", it.get("account_id") or "") # 2019년 이전 코드는 앞부분이 다르므로 통일
    title = re.sub(r"\s", "", it.get("account_nm") or "")              # 표준 코드가 없을 때 볼 계정 이름
    if it.get("sj_div") == "BS" and title in ("자산총계", "부채총계"):  # 총계는 이름만으로도 분명하므로
        return title                                                   # 이름으로 찾기
    if it.get("sj_div") in ("IS", "CIS") and title == "영업수익":      # 카카오처럼 매출을 영업수익으로 적는 회사는
        return "매출"                                                  # 매출로 읽기
    return ITEMS.get(code)                                             # 나머지는 코드로 찾기


def quarterly(reports):
    """보고서들을 '그 분기 석 달의 금액'으로 통일한다. reports: {(연도, 분기): 항목 목록}"""
    amount, total = {}, {}                                             # 보고서 금액과 누적 금액
    for when, items in reports.items():                                # 보고서마다
        for it in items:                                               # 항목마다
            name = account_name(it)                                    # 우리가 쓰는 계정인지
            place = {"IS": "손익", "CIS": "손익", "BS": "재무", "CF": "현금"}.get(it.get("sj_div"))  # 어느 표인지
            if not name or not place or (*when, name) in amount:       # 필요 없거나 이미 읽었으면
                continue                                               # 넘어가기
            amount[(*when, name)] = to_number(it.get("thstrm_amount")) # 당기 금액
            add = to_number(it.get("thstrm_add_amount"))               # 누적 금액
            total[(*when, name)] = add if not np.isnan(add) else amount[(*when, name)]  # 누적이 없으면 당기 금액
    rows = {}                                                          # 분기별 결과
    for (y, q, name), v in amount.items():                             # 값마다
        if name in FLOW and q == 4:                                    # 손익의 4분기는
            v = v - total.get((y, 3, name), np.nan)                    # 연간에서 3분기 누적을 빼기
        elif name == "영업현금흐름" and q > 1:                         # 현금흐름은 항상 누적이므로
            v = v - amount.get((y, q - 1, name), np.nan)               # 직전 분기 누적을 빼기
        rows.setdefault(pd.Period(f"{y}Q{q}", "Q"), {})[name] = v      # 분기 자리에 넣기
    if not rows:                                                       # 하나도 없으면
        raise RuntimeError("재무제표 데이터가 없습니다. 연결/개별 기준을 바꿔 보세요.")  # 안내
    t = pd.DataFrame(rows).T.sort_index()                              # 분기 × 계정 표
    return t.reindex(pd.period_range(t.index.min(), t.index.max(), freq="Q"))  # 빠진 분기는 빈칸으로


def fetch(corp_code, start, end, fs_div="CFS"):
    """여러 해의 보고서를 받아 분기 표로 만든다. CFS는 연결, OFS는 개별."""
    reports = {}                                                       # 보고서 모음
    for year in range(max(start, 2015), end + 1):                      # 2015년부터 제공
        for code, q in REPORTS:                                        # 보고서 네 가지
            data = call("fnlttSinglAcntAll.json", corp_code=corp_code, bsns_year=str(year), reprt_code=code, fs_div=fs_div).json()  # 받기
            if data.get("status") == "000":                            # 정상
                reports[(year, q)] = data["list"]                      # 저장
            elif data.get("status") != "013":                          # 013은 '자료 없음'이라 넘어가고, 그 밖은 오류
                raise RuntimeError(f"OpenDART 오류 {data.get('status')}: {data.get('message')}")  # 이유 알리기
            time.sleep(0.2)                                            # 서버에 부담을 주지 않게 쉬기
    return quarterly(reports)                                          # 분기 금액으로 통일

