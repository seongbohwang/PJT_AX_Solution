"""과거 주가 반응을 잴 이벤트의 이름과, 공시 제목·실적으로 이벤트를 나누는 규칙. 수집·통계·화면이 함께 쓴다."""
import math                                               # 빈 값 확인
import re                                                 # 글자 규칙을 다루는 도구

EVENTS = {                                                # 이벤트 → 화면에 쓸 이름, 상태, 설명
    "earn_흑자전환": {"ko": "영업이익 흑자 전환", "level": "good", "help": ""},
    "earn_적자전환": {"ko": "영업이익 적자 전환", "level": "alert", "help": ""},
    "earn_크게증가": {"ko": "영업이익 30% 넘게 증가", "level": "good", "help": ""},
    "earn_크게감소": {"ko": "영업이익 30% 넘게 감소", "level": "caution", "help": ""},
    "earn_적자지속": {"ko": "영업이익 적자 지속", "level": "caution", "help": ""},
    "earn_비슷": {"ko": "영업이익 비슷", "level": "neutral", "help": ""},
    "rights_offering": {"ko": "유상증자 결정", "level": "caution", "help": "새 주식을 팔아 돈을 모읍니다. 주식 수가 늘어 기존 주주의 몫이 줄 수 있습니다."},
    "cb": {"ko": "전환사채 발행 결정", "level": "caution", "help": "나중에 주식으로 바꿀 수 있는 빚입니다. 주식으로 바뀌면 주식 수가 늘어납니다."},
    "bw": {"ko": "신주인수권부사채 발행 결정", "level": "caution", "help": "새 주식을 살 권리가 붙은 빚입니다. 권리를 쓰면 주식 수가 늘어납니다."},
    "bonus_issue": {"ko": "무상증자 결정", "level": "neutral", "help": "주주에게 주식을 공짜로 나눠 줍니다. 회사 가치는 그대로이고 주식 수만 늘어납니다."},
    "capital_reduction": {"ko": "감자 결정", "level": "caution", "help": "주식 수를 줄입니다. 쌓인 손실을 털어 내려는 경우가 많습니다."},
    "buyback": {"ko": "자기주식 취득 결정", "level": "good", "help": "회사가 자기 주식을 사들입니다. 시장에 도는 주식이 줄어듭니다."},
    "owner_change": {"ko": "최대주주 변경", "level": "caution", "help": "회사의 주인이 바뀝니다. 경영 방향이 달라질 수 있습니다."},
    "supply_contract": {"ko": "단일판매·공급계약 체결", "level": "neutral", "help": "큰 계약을 맺었다는 공시입니다. 매출 대비 규모를 함께 보세요."},
    "suspension": {"ko": "영업·생산 정지", "level": "alert", "help": "사업의 일부를 멈췄다는 공시입니다."},
    "lawsuit": {"ko": "소송 제기", "level": "caution", "help": "회사가 소송을 당하거나 걸었다는 공시입니다."},
}
TITLES = [                                                # 공시 제목 → 이벤트 (위에서부터 먼저 맞는 것)
    (r"유상증자결정", "rights_offering"), (r"전환사채권발행결정", "cb"), (r"신주인수권부사채권발행결정", "bw"),
    (r"무상증자결정", "bonus_issue"), (r"감자결정", "capital_reduction"), (r"자기주식취득결정", "buyback"),
    (r"최대주주변경(?!을수반하는주식담보)", "owner_change"), (r"단일판매ㆍ?공급계약체결", "supply_contract"),
    (r"영업정지|생산중단", "suspension"), (r"소송등의제기", "lawsuit"),
]
SKIP = re.compile(r"정정|첨부|취소|철회|해지|자회사|종속회사|결과|연장")  # 고친 공시, 자회사 일, 다른 단계 공시는 빼기


def filing_kind(title):
    """공시 제목으로 이벤트를 고른다. 해당 없으면 None."""
    t = re.sub(r"\s", "", title or "")                                 # 빈칸 없애기
    if SKIP.search(re.sub(r"^\[.*?\]", "", t)) or t.startswith("["):  # 정정 공시 등은
        return None                                                    # 빼기
    return next((k for p, k in TITLES if re.search(p, t)), None)       # 처음 맞는 것


def earning_kind(now, old):
    """올해와 1년 전 같은 기간 영업이익으로 실적 이벤트를 나눈다."""
    if now is None or old is None or math.isnan(now) or math.isnan(old):  # 값이 없으면
        return None                                                    # 판단 안 함
    if old < 0 <= now:                                                 # 적자에서 흑자
        return "흑자전환"                                              # 흑자 전환
    if old >= 0 > now:                                                 # 흑자에서 적자
        return "적자전환"                                              # 적자 전환
    if old < 0 and now < 0:                                            # 둘 다 적자
        return "적자지속"                                              # 적자 지속
    if old > 0 and now >= old * 1.3:                                   # 30% 넘게 늘면
        return "크게증가"                                              # 증가
    if old > 0 and now <= old * 0.7:                                   # 30% 넘게 줄면
        return "크게감소"                                              # 감소
    return "비슷"                                                      # 그 밖
