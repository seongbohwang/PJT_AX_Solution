from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(trim_whitespace=True, allow_blank=False, max_length=1000)
    language = serializers.ChoiceField(choices=("ko", "en"), required=False, default="ko")
