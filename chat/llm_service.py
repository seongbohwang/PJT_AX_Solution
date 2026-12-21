import os


def generate_answer(message: str, language: str = "ko") -> str:
    """LLM provider integration point.

    Replace this fallback with an API client or on-premise model call.
    """
    provider = os.environ.get("LLM_PROVIDER", "demo")
    if provider == "demo":
        if language == "en":
            return f"Demo mode is active. Your message: \"{message}\""
        return (
            "현재 데모 모드입니다. "
            f"입력하신 메시지: \"{message}\""
        )

    if language == "en":
        return "LLM_PROVIDER is set, but the provider integration has not been added yet."
    return "LLM_PROVIDER 설정은 되었지만, 아직 실제 연결 코드를 추가하지 않았습니다."
