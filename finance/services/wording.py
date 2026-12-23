"""최근 2년치 사업보고서에서 확인할 문장을 찾아 작년 문장과 짝짓는다. AI를 쓰지 않고, 위험을 확정하지 않는다."""
import html                                               # &amp; 같은 기호를 글자로 바꾸는 도구
import io                                                 # 받은 파일을 메모리에서 여는 도구
import re                                                 # 글자 규칙을 다루는 도구
import zipfile                                            # 압축을 푸는 도구
import pandas as pd                                       # 표를 다루는 도구
from . import dart                                        # OpenDART 호출

TOPICS = {                                                # 확인할 주제 → 찾을 표현
    "계속기업": r"계속기업.{0,80}(의문|중요한 ?불확실성)|(의문|불확실성).{0,40}계속기업",
    "빚 상환": r"기한의? ?이익.{0,12}상실|(약정|재무비율|제한조항).{0,30}(위반|미준수|준수하지|충족하지)|"
             r"(원리금|이자|차입금|사채|대출금).{0,20}(연체|지급하지 못|상환하지 못)|상환.{0,6}유예|채무불이행.{0,6}(발생하였|상태|선언)",
    "소송·파산·압류": r"지급명령|파산 ?신청|회생 ?절차|회생 ?신청|가압류|압류|피고로|피소",
    "횡령·배임": r"횡령|배임",
    "감사·내부통제": r"의견 ?거절|한정 ?의견|(의견|내부회계|검토).{0,25}(부적정|비적정)|중요한 ?취약점|재무제표.{0,10}재작성",
    "거래정지·상장": r"거래 ?정지|상장적격성|관리종목|상장폐지",
}
FIND = {k: re.compile(v) for k, v in TOPICS.items()}      # 미리 준비한 규칙
SKIP = re.compile(r"감사증거|우리의 (책임|목적)|책임이 있|책임도|결론을 내|기준서|간주|정의(됩|되|합|하)|해당 ?사항 ?없|해당 ?없|자본위험|합리적인 기대|신용위험이|"
                  r"채무불이행(에 대한|시| 사건| 발생| 확률|이나 연체)|발생확률|손실률|모니터링|유동성에 대한|절차의 선택|재작성 등 유의|미상환 ?(잔액|권면|사채)|"
                  r"미결제약정|의견변형사유|시정조치계획|부정위험|대처방안|평가기준|상장폐지일|연체율|"
                  r"(존재|발생|해당|발견|제기|계류|지정|사실|내역).{0,12}(않|없)")  # 일반 설명, 표 제목, '없다'는 문장
MAYBE = re.compile(r"경우|때에는|하거나|수 있|여부를|않도록|없도록")   # 아직 일어나지 않은 가정
FACT = re.compile(r"못하였|못했|못하고|위반하였|위반하여|위반으로|상실하였|상실되|미준수|연체되|연체하|연체 중|제기하였|제기되|신청하였|나타냅|의미합|초래|불러")  # 이미 일어난 일
SAME, NEAR = 0.8, 0.45                                    # 같은 문장, 바뀐 문장으로 볼 닮은 정도


def reports(corp, today):
    """최근 사업보고서 두 개의 (연도, 접수번호, 제출일). 오래된 것부터."""
    d = dart.call("list.json", corp_code=corp, bgn_de=f"{today - pd.DateOffset(months=42):%Y%m%d}", end_de=f"{today:%Y%m%d}",
                  pblntf_detail_ty="A001", last_reprt_at="N", page_count="100").json()  # 사업보고서 목록
    if d.get("status") not in ("000", "013"):                          # 013은 '자료 없음'
        raise RuntimeError(f"OpenDART 오류 {d.get('status')}: {d.get('message')}")  # 이유 알리기
    found = {}                                                         # 연도 → 보고서
    for i in sorted(d.get("list", []), key=lambda i: i["rcept_dt"]):   # 먼저 낸 것부터
        m = re.fullmatch(r"사업보고서 \((\d{4})\.12\)", i["report_nm"].strip())  # 처음 낸 보고서만(정정본 제외)
        if m:                                                          # 맞으면
            found.setdefault(int(m[1]), i)                             # 기억
    years = sorted(found)[-2:]                                         # 최근 두 해
    if len(years) < 2 or years[1] - years[0] != 1:                     # 이어진 두 해가 아니면
        raise RuntimeError("비교할 최근 2년치 사업보고서가 DART에 없습니다.")  # 안내
    return [(y, found[y]["rcept_no"], pd.to_datetime(found[y]["rcept_dt"])) for y in years]  # 두 보고서


def plain(raw):
    """보고서 원문을 줄글로 바꾼다. 표는 한 행을 한 줄로 만든다."""
    s = re.sub(r"\s+", " ", raw)                                       # 원본의 줄바꿈은 뜻이 없으므로 없애기
    s = re.sub(r"(?i)<tr\b.*?</tr>", lambda m: "\n" + re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</t[deuh]>", " | ", m[0])) + "\n", s)  # 표의 행
    s = re.sub(r"(?i)</(p|title|cover-title|table)>|<br\s*/?>|&amp;cr;|&cr;", "\n", s)  # 문단 끝에서 줄 바꾸기
    s = html.unescape(re.sub(r"<[^>]+>", "", s))                       # 태그 없애기
    return [re.sub(r"\s+", " ", x).strip() for x in s.split("\n") if x.strip()]  # 빈 줄 빼기


def document(number):
    """보고서 하나를 받아 줄 목록으로 돌려준다. 첨부된 감사보고서도 들어 있다."""
    raw = dart.call("document.xml", rcept_no=number).content           # 압축 파일 받기
    if not raw.startswith(b"PK"):                                      # 압축 파일이 아니면
        raise RuntimeError("DART에서 보고서 원문을 받지 못했습니다. 잠시 뒤 다시 시도하세요.")  # 안내
    pack, lines = zipfile.ZipFile(io.BytesIO(raw)), []                 # 압축 풀기
    for name in sorted(pack.namelist()):                               # 파일마다
        data = pack.read(name)                                         # 내용
        try:                                                           # 글자 저장 방식이 두 가지이므로
            text = data.decode("utf-8")                                # 새 방식
        except UnicodeDecodeError:                                     # 아니면
            text = data.decode("cp949", "replace")                     # 옛 방식
        lines += ["", *plain(text)] if lines else plain(text)          # 모으기(빈 줄은 첨부 문서의 시작)
    return lines                                                       # 줄 목록


def sentences(lines):
    """줄을 문장으로 나눈다. (문장, 가장 가까운 제목)"""
    out, title = [], ""                                                # 결과, 지금 제목
    for line in lines:                                                 # 줄마다
        if not line:                                                   # 첨부 문서가 시작되면
            title = "첨부 문서(감사보고서 등)"                          # 제목 바꾸기
        if len(line) <= 30 and "다." not in line and re.match(r"(\d{1,2}|[IVX]+|[가-하])\. ?\S", line) and "|" not in line:  # 제목처럼 생겼으면
            title = line                                               # 기억
        parts = [line] if "|" in line else re.split(r"(?<=다\.)\s*", line)  # 표는 그대로, 글은 문장으로
        out += [(p.strip(), title) for p in parts if len(p.strip()) >= 15]  # 너무 짧은 것은 빼기
    return out                                                         # 문장들


def pieces(text):
    """문장이 닮았는지 재기 위해 숫자와 회사 호칭을 빼고 세 글자씩 자른다."""
    s = re.sub(r"연결실체|연결회사|지배기업|당사|회사|연결재무제표|재무제표|[^가-힣A-Za-z]", "", text)  # 뜻에 영향이 적은 것 빼기
    return {s[i:i + 3] for i in range(len(s) - 2)}                     # 조각들


def alike(a, b):
    """두 문장이 닮은 정도(0~1)."""
    return len(a & b) / len(a | b) if a and b else 0.0                 # 겹치는 비율


def topic(text):
    """확인할 문장이면 주제를 돌려준다."""
    table = "|" in text                                                # 표의 행인지
    if SKIP.search(text) or (MAYBE.search(text) and not FACT.search(text)):  # 일반 설명이나 가정이면
        return None                                                    # 빼기
    if (table and not re.search(r"\d", text)) or (not table and len(text) < 35 and "다." not in text):  # 표 제목이나 소제목이면
        return None                                                    # 빼기
    return next((k for k, r in FIND.items() if r.search(text)), None)  # 처음 맞는 주제


def compare(old, new):
    """올해 확인할 문장을 찾아 가장 닮은 작년 문장과 짝짓는다."""
    past = [(s, pieces(s)) for s, _ in sentences(old)]                 # 작년 문장 전체
    rows, seen = [], []                                                # 결과, 이미 고른 문장
    for s, title in sentences(new):                                    # 올해 문장마다
        k = topic(s)                                                   # 주제
        p = pieces(s) if k else set()                                  # 조각
        if not p or any(alike(p, q) >= 0.7 for q in seen):             # 관련 없거나 연결·별도에 되풀이된 문장이면
            continue                                                   # 넘어가기
        seen.append(p)                                                 # 기억
        near, before = max(((alike(p, q), t) for t, q in past), default=(0.0, ""))  # 가장 닮은 작년 문장
        state = "작년에도 있음" if near >= SAME else "내용 바뀜" if near >= NEAR else "새로 나옴"  # 상태
        rows.append([state, k, s, before if near >= NEAR else "", title])  # 추가
    t = pd.DataFrame(rows, columns=["상태", "주제", "올해 문장", "작년 문장", "위치"])  # 표
    order = {"새로 나옴": 0, "내용 바뀜": 1, "작년에도 있음": 2}       # 보여 줄 순서
    return t.sort_values("상태", key=lambda c: c.map(order), kind="stable").reset_index(drop=True)  # 달라진 것부터


def intro(lines):
    """사업의 개요에서 무슨 회사인지 말하는 문장을 두 개까지 고른다. 원문 그대로 쓴다."""
    begin = next((i for i, x in enumerate(lines) if len(x) < 40 and re.match(r"1\. ?(\(.*?\) ?)?사업의 ?개요", x)), None)  # 시작 줄
    if begin is None:                                                  # 없으면
        return ""                                                      # 빈 글
    part = []                                                          # 개요의 줄
    for x in lines[begin + 1:begin + 40]:                              # 다음 줄부터
        if re.match(r"2\. ?\S", x) and len(x) < 40:                    # 다음 제목이면
            break                                                      # 그만
        part.append(x)                                                 # 모으기
    text = [re.sub(r"^(\[.*?\]|[가-하]\.|\(\d+\)|[-·○■□▶])\s*", "", s) for s, _ in sentences(part) if "|" not in s and s.endswith("다.") and not re.search(r"참조|참고", s)]  # 문장만
    good = [s for s in text if re.search(r"영위|제조|생산|판매|개발|공급|제공|운영|주력|주요 ?(사업|제품)|지주회사", s) and len(s) <= 220]  # 하는 일을 말하는 문장
    good = [s for s in good if not re.search(r"노력|강화|극대화|공고히|경쟁력|이에 따라", s)] or good or text[:1]  # 자랑이나 다짐은 빼기
    begin = next((i for i, s in enumerate(good) if re.search(r"당사|회사는|당그룹|연결", s)), 0)  # 회사를 말하는 첫 문장
    good = good[begin:] or [""]                                        # 그 문장부터
    return " ".join(good[:2]) if len(" ".join(good[:2])) <= 220 else good[0]  # 짧으면 두 문장, 길면 한 문장


def audit(lines):
    """감사보고서 본문에서 감사의견을 읽는다. 분명하지 않으면 빈 글."""
    said = [s for s, _ in sentences(lines) if "의견으로는" in s and re.search(r"공정하게 ?표시", s) and "재무제표" in s]  # 의견 문장
    if any("표시하고 있지 않" in s for s in said):                      # 공정하지 않다고 했으면
        return "부적정의견"                                            # 부적정
    return ("한정의견" if any("제외하고" in s for s in said) else "적정의견") if said else ""  # 한정 또는 적정


def check(corp, today):
    """한 회사의 두 보고서를 받아 비교한다. (보고서 정보, 문장 표, 회사 소개, 감사의견, 최근 보고서 원문)"""
    two = reports(corp, today)                                         # 보고서 두 개
    old, new = (document(n) for _, n, _ in two)                        # 원문
    return two, compare(old, new), intro(new), audit(new), new         # 비교와 요약에 쓸 글
