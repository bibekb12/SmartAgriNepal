from rest_framework import serializers

from .models import ConsultationAnswer, ConsultationQuery


class ConsultationAnswerSerializer(serializers.ModelSerializer):
    expert_email = serializers.EmailField(source="expert.email", read_only=True)
    expert_name = serializers.SerializerMethodField()
    expert_verified = serializers.BooleanField(source="expert.is_verified_expert", read_only=True)

    class Meta:
        model = ConsultationAnswer
        fields = [
            "id",
            "query",
            "expert",
            "expert_email",
            "expert_name",
            "expert_verified",
            "body",
            "is_accepted",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "query", "expert", "is_accepted", "created_at", "updated_at"]

    def get_expert_name(self, obj):
        profile = getattr(obj.expert, "expert_profile", None)
        return getattr(profile, "full_name", None) or obj.expert.username


class ConsultationAnswerCreateSerializer(serializers.Serializer):
    body = serializers.CharField(min_length=5)


class ConsultationQuerySerializer(serializers.ModelSerializer):
    farmer_email = serializers.EmailField(source="farmer.email", read_only=True)
    crop_name = serializers.CharField(source="crop.name", read_only=True, default=None)
    answers = ConsultationAnswerSerializer(many=True, read_only=True)
    answers_count = serializers.IntegerField(source="answers.count", read_only=True)

    class Meta:
        model = ConsultationQuery
        fields = [
            "id",
            "farmer",
            "farmer_email",
            "crop",
            "crop_name",
            "title",
            "description",
            "district",
            "status",
            "answers",
            "answers_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "farmer", "status", "answers", "answers_count", "created_at", "updated_at"]