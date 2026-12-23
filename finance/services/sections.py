"""사업보고서 본문에서 장(I~XII)과 절을 찾아, 초보자가 확인할 문장을 원문 그대로 고른다. 문장을 새로 쓰지 않는다."""
import re                                                 # 글자 규칙을 다루는 도구
from .wording import sentences                            # 줄을 문장으로 나누는 도구

ROMAN = re.compile(r"^(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII)\. ?(\S.{0,40})$")  # 장 제목
BOILER = re.compile(r"기재하지|기재를 생략|해당사항|해당 ?사항이? 없|참조하|참고하시|생략|다음과 같습니다|아래와 같습니다|아래 표|별도로 기재|"
                    r"작성기준일|단위 ?:|를 기재|을 기재|기재한다|의 경우 기재|공시서류|제출일 현재|결산자료는|한다\.$|^☞|^\(주\d?\)|^이하 ")  # 내용 없는 안내 문장
GUIDE = [                                                 # 확인할 곳: (영역, 장, 절 제목에 있는 말, 고를 문장의 말, 무엇을 보나)
    ("사업", "II", "사업의 개요", r"매출|제품|사업|시장|고객", "무엇을 팔아 돈을 버는지, 주력 제품이 매출에서 차지하는 비중"),
    ("매출", "II", "매출 및 수주", r"매출|수주|수출|내수|판매", "어떤 제품이 어디에 얼마나 팔렸는지, 앞으로 받을 수주가 남아 있는지"),
    ("위험", "II", "위험관리", r"위험|환율|이자율|원재료|가격", "환율, 금리, 원재료 값이 바뀌면 회사가 어떤 영향을 받는지"),
    ("경영진단", "IV", "", r"매출|영업이익|증가|감소|원인|때문|개선|악화|수익성", "경영진이 직접 설명한 실적 변화의 이유"),
    ("유동성", "IV", "유동성", r"유동성|차입|자금|현금|상환", "빚을 갚을 돈이 충분한지, 돈을 어떻게 마련하는지"),
    ("감사", "V", "", r"의견|강조사항|핵심감사|계속기업|불확실성", "회계사가 재무제표를 믿을 수 있다고 했는지, 따로 강조한 위험이 있는지"),
    ("자금조달", "III", "자금조달", r"유상증자|전환사채|사채|조달|사용", "새 주식이나 빚으로 모은 돈을 어디에 썼는지"),
    ("배당", "III", "배당", r"배당|주주환원|자기주식", "배당을 얼마나, 어떤 원칙으로 주는지"),
    ("주주", "VII", "", r"최대주주|변동|지분|특수관계", "최대주주가 누구이고 지분이 바뀌었는지"),
    ("투자자 보호", "XI", "", r"소송|우발|제재|채무보증|담보|약정", "진행 중인 소송, 남에게 서 준 보증, 받은 제재"),
]
NAMES = {"I": "I. 회사의 개요", "II": "II. 사업의 내용", "III": "III. 재무에 관한 사항", "IV": "IV. 이사의 경영진단 및 분석의견",
         "V": "V. 회계감사인의 감사의견 등", "VII": "VII. 주주에 관한 사항", "XI": "XI. 그 밖에 투자자 보호를 위하여 필요한 사항"}


def chapters(lines):
    """장 번호 → (시작 줄, 끝 줄). 처음 나온 장 제목만 쓴다."""
    found = []                                                         # (번호, 줄)
    for i, line in enumerate(lines):                                   # 줄마다
        m = ROMAN.match(line) if len(line) < 45 and "|" not in line else None  # 장 제목인지
        if m and m[1] not in [f for f, _ in found]:                    # 처음 나온 장이면
            found.append((m[1], i))                                    # 기억
    ends = [i for _, i in found[1:]] + [len(lines)]                    # 다음 장 시작이 이 장의 끝
    return {f: (i, e) for (f, i), e in zip(found, ends)}               # 장 → 범위


def part(lines, span, title):
    """장 안에서 제목에 title이 들어간 절의 줄들. title이 비면 장 전체."""
    begin, end = span                                                  # 장 범위
    if not title:                                                      # 장 전체이면
        return lines[begin + 1:end]                                    # 그대로
    for i in range(begin + 1, end):                                    # 장 안에서
        line = lines[i]                                                # 줄
        if len(line) < 45 and title in line and re.match(r"\d{1,2}\. ?", line):  # 절 제목이면
            stop = next((j for j in range(i + 1, end) if len(lines[j]) < 45 and re.match(r"\d{1,2}\. ?\S", lines[j]) and "|" not in lines[j]), end)  # 다음 절
            return lines[i + 1:stop]                                   # 그 절
    return []                                                          # 못 찾음


def pick(lines, words, n=3):
    """설명하는 문장을 n개까지 고른다. 정해 둔 말이 든 문장을 먼저."""
    good = [re.sub(r"^[\s*※☞·\-]+", "", s) for s, _ in sentences(lines)]  # 앞의 기호 빼기
    good = [s for s in good if "|" not in s and re.match(r"[가-힣A-Za-z0-9(]", s) and s.endswith("다.") and 25 <= len(s) <= 320 and not BOILER.search(s)]  # 설명 문장
    hit = [s for s in good if re.search(words, s)]                     # 말이 든 문장
    seen, out = set(), []                                              # 고른 것
    for s in hit + good:                                               # 말이 든 문장 먼저
        key = re.sub(r"\W", "", s)[:40]                                # 같은 문장 확인용
        if key not in seen:                                            # 처음이면
            seen.add(key)                                              # 기억
            out.append(re.sub(r"^(\(\d+\)|[가-하]\.|\d\)|[-·○■□▶※])\s*", "", s))  # 앞 번호 빼고 추가
        if len(out) == n:                                              # 다 골랐으면
            break                                                      # 그만
    return out                                                         # 문장들


def guide(lines):
    """확인할 곳마다 (영역, 장 이름, 절, 무엇을 보나, 원문 문장들)."""
    spans, out = chapters(lines), {}                                   # 장 범위, 결과
    for key, roman, title, words, what in GUIDE:                       # 확인할 곳마다
        if roman not in spans:                                         # 장이 없으면
            continue                                                   # 넘어가기
        chosen = pick(part(lines, spans[roman], title), words)         # 문장 고르기
        out[key] = {"chapter": NAMES.get(roman, roman), "section": title, "what": what, "quotes": chosen}  # 저장
    return out                                                         # 결과
