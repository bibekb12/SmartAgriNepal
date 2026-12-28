from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminUserRole, IsVerifiedExpert
from common.pagination import StandardResultsPagination

from .models import ConsultationQuery
from .serializers import (
    ConsultationAnswerCreateSerializer,
    ConsultationAnswerSerializer,
    ConsultationQuerySerializer,
)
from .services import create_consultation_answer


class ConsultationQueryListCreateView(APIView):
    http_method_names = ["get", "post", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = (
            ConsultationQuery.objects.select_related("farmer", "crop")
            .prefetch_related("answers__expert__expert_profile")
        )
        if status_param := (request.query_params.get("status") or "").strip().lower():
            qs = qs.filter(status=status_param)
        if district := (request.query_params.get("district") or "").strip():
            qs = qs.filter(district__iexact=district)
        if request.query_params.get("mine") == "true":
            qs = qs.filter(farmer=request.user)

        paginator = StandardResultsPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = ConsultationQuerySerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = ConsultationQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        query = serializer.save(farmer=request.user)
        return Response(ConsultationQuerySerializer(query).data, status=status.HTTP_201_CREATED)


class ConsultationQueryDetailView(APIView):
    http_method_names = ["get", "patch", "delete", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get_object(self, pk):
        return get_object_or_404(
            ConsultationQuery.objects.select_related("farmer", "crop").prefetch_related(
                "answers__expert__expert_profile"
            ),
            pk=pk,
        )

    def get(self, request, pk):
        query = self.get_object(pk)
        return Response(ConsultationQuerySerializer(query).data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        query = self.get_object(pk)
        user = request.user
        is_admin = user.role == "admin" or user.is_staff
        if query.farmer_id != user.id and not is_admin:
            return Response({"detail": "Not allowed to update this query."}, status=status.HTTP_403_FORBIDDEN)

        next_status = request.data.get("status")
        if next_status in dict(ConsultationQuery.Status.choices):
            query.status = next_status
            query.save(update_fields=["status", "updated_at"])
        return Response(ConsultationQuerySerializer(query).data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        query = self.get_object(pk)
        user = request.user
        is_admin = user.role == "admin" or user.is_staff
        if query.farmer_id != user.id and not is_admin:
            return Response({"detail": "Not allowed to delete this query."}, status=status.HTTP_403_FORBIDDEN)
        query.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ConsultationAnswerCreateView(APIView):
    http_method_names = ["post", "head", "options"]

    def get_permissions(self):
        return [IsAuthenticated(), IsVerifiedExpert()]

    def post(self, request, pk):
        query = get_object_or_404(ConsultationQuery, pk=pk)
        serializer = ConsultationAnswerCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        answer = create_consultation_answer(
            query=query,
            expert=request.user,
            body=serializer.validated_data["body"],
        )
        return Response(ConsultationAnswerSerializer(answer).data, status=status.HTTP_201_CREATED)