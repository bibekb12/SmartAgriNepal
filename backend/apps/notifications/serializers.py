from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "kind",
            "title",
            "message",
            "target_url",
            "is_read",
            "read_at",
            "created_at",
        ]
        read_only_fields = ["id", "kind", "title", "message", "target_url", "read_at", "created_at"]