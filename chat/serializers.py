from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(trim_whitespace=True, allow_blank=False)
    language = serializers.ChoiceField(choices=("ko", "en"), required=False, default="ko")
