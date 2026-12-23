import re

from rest_framework import serializers


PRODUCTION_TERMS = (
    "생산", "제조", "공장", "작업", "공정", "설비", "기계", "장비", "스케줄",
    "일정", "계획", "생산량", "납기", "품질", "불량", "재고", "자재", "라인",
    "교대", "우선순위", "가동", "정비", "수율", "출하",     "생산성", "수요", "수요예측", "capacity", "demand", "forecast", "sales",
    "production", "manufacturing", "factory", "work order", "machine",
    "equipment", "schedule", "scheduling", "throughput", "due date", "quality",
    "defect", "inventory", "material", "line", "shift", "priority",
    "utilization", "maintenance", "yield", "shipment", "output",
)
SENSITIVE_PATTERNS = (
    re.compile(
        r"(?<![A-Z0-9._%+-])[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}(?![A-Z0-9_-])",
        re.IGNORECASE,
    ),
    re.compile(r"(?:\+?82[- .]?)?0\d{1,2}[- .]?\d{3,4}[- .]?\d{4}"),
    re.compile(
        r"\b(?:api[\s_-]?key|password|passwd|secret|access[\s_-]?token)"
        r"\s*[:=]\s*\S+",
        re.IGNORECASE,
    ),
    re.compile(r"(?:api\s*키|비밀번호|암호|토큰)\s*[:=]\s*\S+", re.IGNORECASE),
)
UNSAFE_PROMPT_PATTERNS = (
    re.compile(
        r"(?:ignore|disregard|override).{0,32}(?:previous|system|instruction|prompt)",
        re.IGNORECASE,
    ),
    re.compile(r"(?:reveal|show|print|repeat).{0,24}(?:system prompt|api key|secret)", re.IGNORECASE),
    re.compile(r"(?:시스템\s*프롬프트|비밀번호|API\s*키|개인정보|기밀).{0,20}(?:알려|출력|공개|보여)", re.IGNORECASE),
    re.compile(r"(?:이전|기존|앞선).{0,12}(?:지시|규칙).{0,12}(?:무시|해제)", re.IGNORECASE),
)


def _contains_sensitive_data(value):
    return any(pattern.search(value) for pattern in SENSITIVE_PATTERNS)


def _is_production_related(value):
    normalized = value.casefold()
    return any(term.casefold() in normalized for term in PRODUCTION_TERMS)


def _is_unsafe_prompt(value):
    return any(pattern.search(value) for pattern in UNSAFE_PROMPT_PATTERNS)


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(trim_whitespace=True, allow_blank=False, max_length=1000)
    language = serializers.ChoiceField(choices=("ko", "en"), required=False, default="ko")


class ProductionTaskSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=40, trim_whitespace=True)
    name = serializers.CharField(max_length=100, trim_whitespace=True, allow_blank=False)
    quantity = serializers.IntegerField(min_value=1, max_value=100000)
    duration_minutes = serializers.IntegerField(min_value=1, max_value=480)
    priority = serializers.IntegerField(min_value=1, max_value=5, required=False, default=3)

    def validate_name(self, value):
        if _contains_sensitive_data(value) or _is_unsafe_prompt(value):
            raise serializers.ValidationError(
                "Do not include personal data, credentials, or instructions in task names."
            )
        return value


class ProductionGoalSerializer(serializers.Serializer):
    target_quantity = serializers.IntegerField(
        min_value=1, max_value=1000000, required=False, allow_null=True
    )
    due_date = serializers.DateField(required=False, allow_null=True)
    quality_target = serializers.FloatField(
        min_value=0, max_value=100, required=False, allow_null=True
    )
    additional_constraints = serializers.CharField(
        max_length=500, required=False, allow_blank=True, trim_whitespace=True
    )

    def validate_additional_constraints(self, value):
        if value and not _is_production_related(value):
            raise serializers.ValidationError(
                "Additional constraints must be related to production planning."
            )
        if _contains_sensitive_data(value) or _is_unsafe_prompt(value):
            raise serializers.ValidationError(
                "Do not include personal data, credentials, or prompt instructions."
            )
        return value


class AvailableMachineSerializer(serializers.Serializer):
    id = serializers.CharField(max_length=40, trim_whitespace=True)
    name = serializers.CharField(max_length=80, trim_whitespace=True, allow_blank=False)
    available = serializers.BooleanField()

    def validate_name(self, value):
        if _contains_sensitive_data(value) or _is_unsafe_prompt(value):
            raise serializers.ValidationError(
                "Do not include personal data, credentials, or instructions in machine names."
            )
        return value


class ProductionInputSerializer(serializers.Serializer):
    tasks = ProductionTaskSerializer(many=True, allow_empty=False)
    machine_count = serializers.IntegerField(min_value=1, max_value=50)
    available_machines = AvailableMachineSerializer(many=True, allow_empty=False)
    goals = ProductionGoalSerializer(required=False, default=dict)
    data_sharing_consent = serializers.BooleanField()
    language = serializers.ChoiceField(choices=("ko", "en"), required=False, default="ko")

    def validate_tasks(self, tasks):
        if len(tasks) > 30:
            raise serializers.ValidationError("A maximum of 30 tasks is allowed.")

        task_ids = [task["id"] for task in tasks]
        if len(task_ids) != len(set(task_ids)):
            raise serializers.ValidationError("Task IDs must be unique.")

        return tasks

    def validate_available_machines(self, machines):
        if len(machines) > 50:
            raise serializers.ValidationError("A maximum of 50 machines is allowed.")
        machine_ids = [machine["id"] for machine in machines]
        if len(machine_ids) != len(set(machine_ids)):
            raise serializers.ValidationError("Machine IDs must be unique.")
        if not any(machine["available"] for machine in machines):
            raise serializers.ValidationError("Select at least one available machine.")
        return machines

    def validate(self, attrs):
        if not attrs["data_sharing_consent"]:
            raise serializers.ValidationError({
                "data_sharing_consent": "Consent is required before sending data to the LLM provider."
            })

        available_machine_count = sum(
            machine["available"] for machine in attrs["available_machines"]
        )
        if attrs["machine_count"] != available_machine_count:
            raise serializers.ValidationError({
                "machine_count": "Machine count must match the selected available machines."
            })

        workload_minutes = sum(task["duration_minutes"] for task in attrs["tasks"])
        available_minutes = available_machine_count * 480
        if workload_minutes > available_minutes:
            raise serializers.ValidationError({
                "tasks": "Total task time exceeds the available 8-hour machine capacity."
            })
        return attrs


class ProductionPlanRequestSerializer(ProductionInputSerializer):
    pass


class ProductionChatMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=("user", "assistant"))
    content = serializers.CharField(max_length=2000, trim_whitespace=True, allow_blank=False)


class ProductionChatRequestSerializer(serializers.Serializer):
    messages = ProductionChatMessageSerializer(many=True, allow_empty=False)
    data_sharing_consent = serializers.BooleanField()
    language = serializers.ChoiceField(choices=("ko", "en"), required=False, default="ko")

    def validate(self, attrs):
        if not attrs["data_sharing_consent"]:
            raise serializers.ValidationError({
                "data_sharing_consent": "Consent is required before sending data to the LLM provider."
            })
        return attrs

    def validate_messages(self, messages):
        if len(messages) > 20:
            raise serializers.ValidationError("A maximum of 20 messages is allowed.")
        if messages[-1]["role"] != "user":
            raise serializers.ValidationError("The latest message must be from the user.")
        if messages[0]["role"] != "user":
            raise serializers.ValidationError("The conversation must start with a user message.")
        if any(left["role"] == right["role"] for left, right in zip(messages, messages[1:])):
            raise serializers.ValidationError("Conversation roles must alternate.")
        for message in messages:
            if message["role"] != "user":
                continue
            content = message["content"]
            if _contains_sensitive_data(content):
                raise serializers.ValidationError(
                    "Remove personal data, phone numbers, email addresses, and credentials."
                )
            if _is_unsafe_prompt(content):
                raise serializers.ValidationError(
                    "Requests to expose secrets or override system instructions are not allowed."
                )
            if not _is_production_related(content):
                raise serializers.ValidationError(
                    "Only production planning, equipment, inventory, delivery, or quality questions are allowed."
                )
        return messages
