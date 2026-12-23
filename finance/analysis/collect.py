"""과거 공시·실적·주가를 받아 finance/data/raw/에 저장한다. 중간에 멈춰도 다시 실행하면 이어서 받는다.
실행: python -m finance.analysis.collect prices   (네이버 주가)
      python -m finance.analysis.collect dart     (DART 공시 목록과 실적)"""
import json                                               # 받은 자료를 파일로 저장하는 도구
import sys                                                # 실행할 때 준 값을 읽는 도구
import time                                               # 요청 간격을 두는 도구
from pathlib import Path                                  # 파일 위치를 다루는 도구
import pandas as pd                                       # 표를 다루는 도구
from finance.services import dart, risk                   # DART 호출, 상장사 목록, 주가

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"  # 원자료 폴더
START, END = pd.Timestamp(2020, 1, 1), pd.Timestamp.now().normalize()  # 받을 기간
WAIT = 1.1                                                # DART 요청 간격(초). 한꺼번에 보내면 접속이 막힌다
KINDS = ["A001", "A002", "A003", "B001"]                  # 사업·반기·분기보고서, 주요사항보고서
PERIODS = [(y, c) for y in range(2019, END.year + 1) for c in ("11013", "11012", "11014", "11011")]  # 실적 보고서들


def saved(name, make):
    """이미 받은 것은 파일에서 읽고, 없으면 받아서 저장한다."""
    path = RAW / name                                                  # 저장 위치
    if path.exists():                                                  # 받은 적 있으면
        return json.loads(path.read_text(encoding="utf-8"))            # 그대로 쓰기
    data = make()                                                      # 새로 받기
    path.parent.mkdir(parents=True, exist_ok=True)                     # 폴더 만들기
    tmp = path.with_suffix(".tmp")                                     # 받다가 끊겨도 반쪽 파일이 남지 않게
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")  # 임시로 쓰고
    tmp.replace(path)                                                  # 다 쓰면 이름 바꾸기
    return data                                                        # 돌려주기


def ask(path, **params):
    """DART를 천천히 부른다. 한도 초과나 오류이면 멈춘다."""
    for attempt in range(3):                                           # 연결 문제는 세 번까지
        try:                                                           # 요청 시도
            d = dart.call(path, **params).json()                       # 받기
            break                                                      # 성공
        except RuntimeError:                                           # 연결 문제
            time.sleep(30 * (attempt + 1))                             # 기다렸다가 다시
    else:                                                              # 세 번 모두 실패하면
        raise SystemExit("DART 연결이 계속 실패해 멈춥니다. 나중에 다시 실행하면 이어서 받습니다.")  # 멈추기
    time.sleep(WAIT)                                                   # 다음 요청까지 쉬기
    if d.get("status") not in ("000", "013"):                          # 013은 '자료 없음'
        raise SystemExit(f"DART 오류 {d.get('status')}: {d.get('message')}. 나중에 다시 실행하면 이어서 받습니다.")  # 한도 초과 등
    return d                                                           # 응답


def filings(kind, begin):
    """한 달 동안 나온 한 종류의 공시 목록(모든 회사)."""
    end = min(begin + pd.offsets.MonthEnd(0), END)                     # 그달 마지막 날
    rows = []                                                          # 결과
    for cls in ("Y", "K"):                                             # 코스피, 코스닥만(비상장사는 빼서 요청을 줄인다)
        page = 1                                                       # 쪽 번호
        while True:                                                    # 마지막 쪽까지
            d = ask("list.json", bgn_de=f"{begin:%Y%m%d}", end_de=f"{end:%Y%m%d}", pblntf_detail_ty=kind, corp_cls=cls,
                    page_no=str(page), page_count="100")               # 받기
            rows += [{k: i[k] for k in ("corp_code", "corp_name", "stock_code", "corp_cls", "report_nm", "rcept_no", "rcept_dt")}
                     for i in d.get("list", [])]                       # 필요한 칸만
            if page >= int(d.get("total_page") or 1):                  # 마지막 쪽이면
                break                                                  # 다음 시장
            page += 1                                                  # 다음 쪽
    return rows                                                        # 끝


def results(corps, year, code):
    """한 보고서 시기의 모든 회사 영업이익·매출(누적, 전년 같은 기간 포함)."""
    out = []                                                           # 결과
    for i in range(0, len(corps), 100):                                # 100곳씩
        d = ask("fnlttMultiAcnt.json", corp_code=",".join(corps[i:i + 100]), bsns_year=str(year), reprt_code=code)  # 받기
        out += [{k: x.get(k) for k in ("corp_code", "fs_div", "sj_div", "account_nm", "thstrm_amount", "thstrm_add_amount",
                                         "frmtrm_amount", "frmtrm_add_amount")}
                for x in d.get("list", []) if x.get("account_nm", "").replace(" ", "") in ("매출액", "영업이익", "영업이익(손실)")]  # 필요한 계정만
    return out                                                         # 돌려주기


def run_dart():
    """공시 목록을 달마다 받고, 실적을 보고서 시기마다 받는다."""
    months = pd.date_range(START, END, freq="MS")                      # 달 목록
    for kind in KINDS:                                                 # 공시 종류마다
        for m in months:                                               # 달마다
            saved(f"list/{kind}_{m:%Y%m}.json", lambda: filings(kind, m))  # 받거나 읽기
        print(kind, "공시 목록 완료", flush=True)                       # 진행 상황
    corps = sorted(listed()["고유번호"])                               # 지금 상장사
    for year, code in PERIODS:                                         # 보고서 시기마다
        due = pd.Timestamp(year + 1, 4, 1) if code == "11011" else pd.Timestamp(year, {"11013": 5, "11012": 8, "11014": 11}[code], 20)  # 제출 기한
        if due > END:                                                  # 아직 안 나온 보고서는
            continue                                                   # 넘어가기
        saved(f"results/{year}_{code}.json", lambda: results(corps, year, code))  # 받거나 읽기
        print(year, code, "실적 완료", flush=True)                      # 진행 상황


def listed():
    """상장사 목록(한 번 받아 저장)."""
    return pd.DataFrame(saved("listed.json", lambda: risk.listed_table().to_dict("records")))  # 표로


def run_prices():
    """상장사와 시장 지수의 일별 종가."""
    codes = ["KOSPI", "KOSDAQ", *sorted(listed()["종목코드"])]         # 받을 종목
    for n, code in enumerate(codes, 1):                                # 종목마다
        def get():                                                     # 새로 받을 때만
            time.sleep(0.3)                                            # 네이버에 부담 주지 않게
            s = risk.prices(code, START - pd.DateOffset(months=3), END)  # 종가
            return {f"{d:%Y-%m-%d}": v for d, v in s.items()}           # 날짜 → 종가
        saved(f"prices/{code}.json", get)                              # 받거나 읽기
        if n % 200 == 0:                                               # 가끔 알리기
            print("주가", n, "/", len(codes), flush=True)              # 진행 상황
    print("주가 완료", flush=True)                                     # 끝


if __name__ == "__main__":
    {"dart": run_dart, "prices": run_prices}[sys.argv[1]]()            # 고른 작업 실행
