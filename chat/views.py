import json

from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_POST
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle

from .llm_service import (
    LLMConfigurationError,
    LLMLimitError,
    LLMProviderError,
    generate_answer,
    generate_consultation_answer,
    generate_production_chat,
    generate_production_plan,
)
from .serializers import (
    ChatRequestSerializer,
    ProductionChatRequestSerializer,
    ProductionPlanRequestSerializer,
)


class LLMRequestThrottle(AnonRateThrottle):
    rate = "10/minute"


CONSULTATION_ERRORS = {
    "llm_not_configured": (
        "AI 상담용 GMS API 키와 연결 주소를 확인해 주세요.",
        "Please check the GMS API key and endpoint for AI chat.",
    ),
    "llm_authentication_error": (
        "GMS 인증에 실패했습니다. 관리자에게 API 키와 모델 사용 권한을 확인해 달라고 요청해 주세요.",
        "GMS denied access. Ask the administrator to check the API key and model permissions.",
    ),
    "llm_provider_error": (
        "지금은 AI 상담에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.",
        "AI chat is currently unavailable. Please try again shortly.",
    ),
}


LIMIT_MESSAGES = {
    "gms_tokens_exhausted": (
        "GMS 토큰이 소진되어 지금은 AI 상담을 이용할 수 없습니다. 관리자에게 문의해 주세요.",
        "AI chat is unavailable because the GMS token balance is depleted. Please contact the administrator.",
    ),
    "credit_balance_exhausted": (
        "API 크레딧 잔액이 소진됐습니다. 이 키를 사용하는 조직의 결제 잔액을 확인해 주세요.",
        "API credits are depleted. Check the billing balance for this key's organization.",
    ),
    "organization_spend_limit_exceeded": (
        "조직의 월간 API 지출 한도에 도달했습니다. 조직의 결제 설정을 확인해 주세요.",
        "The organization reached its monthly API spend limit. Check the organization's billing settings.",
    ),
    "project_spend_limit_exceeded": (
        "프로젝트의 API 지출 한도에 도달했습니다. 프로젝트 한도 설정을 확인해 주세요.",
        "The project reached its API spend limit. Check the project settings.",
    ),
    "api_key_spend_limit_exceeded": (
        "이 API 키의 월간 지출 한도에 도달했습니다. 키별 한도 설정을 확인해 주세요.",
        "This API key reached its monthly spend limit. Check its spending limit.",
    ),
    "organization_usage_limit_exceeded": (
        "조직의 API 사용 한도에 도달했습니다. 조직 관리자에게 한도를 확인해 주세요.",
        "The organization reached its API usage limit. Contact the organization administrator.",
    ),
    "llm_insufficient_quota": (
        "사용 가능한 API 할당량이 부족합니다. 이 키가 속한 조직의 API 크레딧과 사용 한도를 확인해 주세요.",
        "Insufficient API quota. Check the API credits and usage limits for this key's organization.",
    ),
    "llm_rate_limit": (
        "짧은 시간에 요청 수나 토큰 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.",
        "The request or token rate limit was reached. Wait before trying again.",
    ),
    "llm_limit_unknown": (
        "AI 제공자가 요청을 제한했습니다(HTTP 429). API 사용 한도와 요청 빈도를 확인해 주세요.",
        "The AI provider limited the request (HTTP 429). Check API quota and request frequency.",
    ),
}


def _llm_error_response(error, language, messages=None):
    if isinstance(error, LLMLimitError):
        ko, en = LIMIT_MESSAGES[error.code]
        return Response(
            {"code": error.code, "error": en if language == "en" else ko},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )
    error_status = (
        status.HTTP_503_SERVICE_UNAVAILABLE
        if isinstance(error, LLMConfigurationError)
        else status.HTTP_502_BAD_GATEWAY
    )
    message = str(error)
    if messages and error.code in messages:
        ko, en = messages[error.code]
        message = en if language == "en" else ko
    return Response(
        {"code": error.code, "error": message},
        status=error_status,
    )


@require_http_methods(["GET", "POST"])
def chat(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body or "{}")
            message = data.get("message", "").strip()
        except json.JSONDecodeError:
            return JsonResponse({"error": "잘못된 JSON 형식입니다."}, status=400)

        if not message:
            return JsonResponse({"error": "메시지를 입력해 주세요."}, status=400)

        try:
            answer = generate_answer(message)
        except LLMConfigurationError as error:
            return JsonResponse({"error": str(error)}, status=503)
        except LLMProviderError as error:
            return JsonResponse({"error": str(error)}, status=502)
        return JsonResponse({"answer": answer})

    return render(request, "chat/index.html")


@api_view(["GET"])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def csrf(request):
    get_token(request)
    return Response({"detail": "CSRF cookie initialized"})


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LLMRequestThrottle])
def chat_api(request):
    serializer = ChatRequestSerializer(data=request.data)
    if not serializer.is_valid():
        language = request.data.get("language", "ko") if isinstance(request.data, dict) else "ko"
        error = (
            "Please enter a message."
            if language == "en"
            else "메시지를 입력해 주세요."
        )
        return Response(
            {"error": error},
            status=status.HTTP_400_BAD_REQUEST,
        )

    message = serializer.validated_data["message"]
    language = serializer.validated_data["language"]
    try:
        answer = generate_consultation_answer(message, language)
    except (LLMConfigurationError, LLMProviderError) as error:
        return _llm_error_response(error, language, CONSULTATION_ERRORS)
    return Response({"answer": answer})


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LLMRequestThrottle])
def production_plan_api(request):
    serializer = ProductionPlanRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    try:
        plan = generate_production_plan(
            data["tasks"],
            data["machine_count"],
            data["language"],
            data["goals"],
            data["available_machines"],
        )
    except (LLMConfigurationError, LLMProviderError) as error:
        return _llm_error_response(error, data["language"])
    return Response(plan)


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LLMRequestThrottle])
def production_chat_api(request):
    serializer = ProductionChatRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({"error": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    try:
        analysis = generate_production_chat(
            messages=data["messages"],
            language=data["language"],
        )
    except (LLMConfigurationError, LLMProviderError) as error:
        return _llm_error_response(error, data["language"])
    return Response({"answer": analysis["summary"], "analysis": analysis})
