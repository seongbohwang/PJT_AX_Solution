"""금융 AX API. 분석은 report.py가 하고, 여기서는 요청을 받아 넘긴다."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from chat.llm_service import LLMConfigurationError, LLMProviderError
from chat.views import CONSULTATION_ERRORS, _llm_error_response

from . import report as service
from .services import insight as ai

MAX_QUERY = 50                                                         # 검색어 최대 글자 수


class ReportThrottle(AnonRateThrottle):
    """분석은 외부 자료를 많이 불러오므로 한 사람당 요청 수를 제한한다."""
    scope = "report"
    rate = "10/min"


@api_view(["GET"])
@permission_classes([AllowAny])
def search(request):
    """회사 이름 일부로 후보를 찾는다."""
    return Response({"results": service.search(request.query_params.get("q", "")[:MAX_QUERY])})


@api_view(["GET"])
@permission_classes([AllowAny])
@throttle_classes([ReportThrottle])
def report(request):
    """한 회사의 해설. 오래 걸리면 30초쯤 걸린다."""
    try:
        return Response(service.report(request.query_params.get("q", "")[:MAX_QUERY]))
    except RuntimeError as e:                                          # 회사를 못 찾음, DART 오류 등 예상한 문제
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class InsightThrottle(AnonRateThrottle):
    """LLM 호출은 토큰을 쓰므로 한 사람당 요청 수를 제한한다."""
    scope = "finance_insight"
    rate = "10/min"


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([InsightThrottle])
def insight(request):
    """재무 지표 해설. 사용자가 LLM 전송에 동의해야 한다."""
    body = request.data if isinstance(request.data, dict) else {}
    language = "en" if body.get("language") == "en" else "ko"
    if body.get("consent") is not True:
        return Response({"error": "LLM 제공자 전송에 동의해야 합니다."}, status=status.HTTP_400_BAD_REQUEST)
    try:
        years, analyses = ai.clean(body)
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    try:
        return Response(ai.explain(years, analyses, language))
    except (LLMConfigurationError, LLMProviderError) as e:
        return _llm_error_response(e, language, CONSULTATION_ERRORS)
