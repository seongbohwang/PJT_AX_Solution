"""재무 분석 지표(숫자)를 LLM에 보내 초보자용 해설을 받는다. 글자 입력은 받지 않아 프롬프트를 바꿀 수 없다."""
import json
import math
import re

from chat.llm_service import LLMProviderError, _complete, gms_config

KEYS = {"liquidity": "유동성", "profitability": "수익성", "leverage": "레버리지(안정성)",
        "efficiency": "효율성(활동성)", "cashflow": "현금흐름"}         # 다섯 가지 분석
LEVELS = {"good", "neutral", "caution"}                                # 판단 등급
LABEL = re.compile(r"[가-힣A-Za-z0-9() %·/]{1,24}")                    # 지표 이름에 쓸 수 있는 글자
YEAR = re.compile(r"\d{4}")                                            # 연도


def clean(payload):
    """화면이 보낸 지표를 검사한다. 이상하면 ValueError."""
    if not isinstance(payload, dict):
        raise ValueError("지표 형식이 올바르지 않습니다.")
    years, analyses = payload.get("years"), payload.get("analyses")
    if not (isinstance(years, list) and 1 <= len(years) <= 6
            and all(isinstance(y, str) and YEAR.fullmatch(y) for y in years)):
        raise ValueError("연도 형식이 올바르지 않습니다.")
    if not (isinstance(analyses, dict) and analyses and set(analyses) <= set(KEYS)):
        raise ValueError("분석 종류가 올바르지 않습니다.")
    out = {}
    for key, rows in analyses.items():
        if not (isinstance(rows, dict) and 1 <= len(rows) <= 6):
            raise ValueError("지표 수가 올바르지 않습니다.")
        for label, values in rows.items():
            ok = (LABEL.fullmatch(label) and isinstance(values, list) and len(values) == len(years)
                  and all(v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v))
                          for v in values))
            if not ok:
                raise ValueError("지표 값이 올바르지 않습니다.")
        out[key] = rows
    return years, out


def parse(content):
    """LLM 답을 정해 둔 모양으로 줄인다. 모양이 틀리면 LLMProviderError."""
    try:
        data = json.loads(content)
        summary = str(data["summary"]).strip()[:600]
        items = [{"key": a["key"], "level": a["level"], "comment": str(a["comment"]).strip()[:400]}
                 for a in data["analyses"] if a.get("key") in KEYS and a.get("level") in LEVELS][:5]
        checks = [str(c).strip()[:200] for c in data.get("checks", []) if str(c).strip()][:3]
    except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
        raise LLMProviderError("The LLM provider returned an invalid response.") from None
    if not summary or not items:
        raise LLMProviderError("The LLM provider returned an invalid response.")
    return {"summary": summary, "analyses": items, "checks": checks}


def explain(years, analyses, language="ko"):
    """검사한 지표로 해설을 받는다."""
    table = "\n".join(f"[{KEYS[k]} / key={k}] " + "; ".join(f"{label}: {values}" for label, values in rows.items())
                      for k, rows in analyses.items())
    lang = "Write all text in English." if language == "en" else "모든 글은 한국어로, 초보 투자자도 이해할 쉬운 말로 쓰세요."
    system = (
        "You are a financial statement analyst. Explain the supplied ratio data for beginners. "
        "Use only the numbers given; never invent figures, company facts, news, or prices. "
        "Describe trends across the years and what each analysis means. "
        "Do not recommend buying or selling and do not predict stock prices. "
        'Return only JSON: {"summary":"2-3 sentences", '
        '"analyses":[{"key":"liquidity|profitability|leverage|efficiency|cashflow", '
        '"level":"good|neutral|caution", "comment":"1-2 sentences citing the numbers"}], '
        '"checks":["up to 3 things to verify in the annual report"]}. '
        f"Include one entry for each supplied analysis. {lang}"
    )
    user = f"Years: {years}\n{table}"
    return parse(_complete([{"role": "system", "content": system}, {"role": "user", "content": user}],
                           json_mode=True, config=gms_config()))
