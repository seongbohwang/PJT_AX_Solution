import json

from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_POST
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.throttling import AnonRateThrottle
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .llm_service import generate_answer
from .serializers import ChatRequestSerializer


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

        answer = generate_answer(message)
        return JsonResponse({"answer": answer})

    return render(request, "chat/index.html")


@api_view(["GET"])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def csrf(request):
    get_token(request)
    return Response({"detail": "CSRF cookie initialized"})


class ChatThrottle(AnonRateThrottle):
    scope = "chat"
    rate = "30/min"


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([ChatThrottle])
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
    answer = generate_answer(message, language)
    return Response({"answer": answer})
