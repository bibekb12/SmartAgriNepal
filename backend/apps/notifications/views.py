from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.pagination import StandardResultsPagination

from .models import Notification
from .serializers import NotificationSerializer
from .services import mark_all_notifications_read, mark_notification_read


class NotificationListView(APIView):
    """
    GET /api/notifications/?is_read=false
    """

    http_method_names = ["get", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Notification.objects.filter(user=request.user)
        unread_count = qs.filter(is_read=False).count()

        is_read_param = request.query_params.get("is_read")
        if is_read_param is not None:
            normalized = is_read_param.strip().lower()
            if normalized in {"true", "1"}:
                qs = qs.filter(is_read=True)
            elif normalized in {"false", "0"}:
                qs = qs.filter(is_read=False)

        paginator = StandardResultsPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = NotificationSerializer(page, many=True)
        response = paginator.get_paginated_response(serializer.data)
        response.data["unread_count"] = unread_count
        return response


class NotificationDetailView(APIView):
    """
    GET /api/notifications/<pk>/
    DELETE /api/notifications/<pk>/
    """

    http_method_names = ["get", "delete", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        return get_object_or_404(Notification, pk=pk, user=request.user)

    def get(self, request, pk):
        notif = self.get_object(request, pk)
        return Response(NotificationSerializer(notif).data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        notif = self.get_object(request, pk)
        notif.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class NotificationMarkReadView(APIView):
    """
    PATCH /api/notifications/<pk>/read/
    """

    http_method_names = ["patch", "head", "options"]
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        notif = get_object_or_404(Notification, pk=pk, user=request.user)
        mark_notification_read(notif)
        return Response(NotificationSerializer(notif).data, status=status.HTTP_200_OK)


class NotificationMarkAllReadView(APIView):
    """
    POST /api/notifications/read-all/
    """

    http_method_names = ["post", "head", "options"]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        updated_count = mark_all_notifications_read(request.user)
        return Response({"marked_read": updated_count, "unread_count": 0}, status=status.HTTP_200_OK)