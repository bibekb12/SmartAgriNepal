from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from common.pagination import StandardResultsPagination

from .models import Farm
from .serializers import FarmSerializer


class FarmListCreateView(APIView):
    """
    GET /api/farms/
    POST /api/farms/
    """

    http_method_names = ["get", "post", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self, request):
        user = request.user
        if user.role == "admin" or user.is_staff:
            qs = Farm.objects.select_related("owner")
        else:
            qs = Farm.objects.filter(owner=user).select_related("owner")

        if district := (request.query_params.get("district") or "").strip():
            qs = qs.filter(district__iexact=district)
        if search := (request.query_params.get("q") or "").strip():
            qs = qs.filter(name__icontains=search)
        return qs

    def get(self, request):
        qs = self.get_queryset(request)
        paginator = StandardResultsPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        serializer = FarmSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request):
        serializer = FarmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        farm = serializer.save(owner=request.user)
        return Response(FarmSerializer(farm).data, status=status.HTTP_201_CREATED)


class FarmDetailView(APIView):
    """
    GET /api/farms/<pk>/
    PUT /api/farms/<pk>/
    PATCH /api/farms/<pk>/
    DELETE /api/farms/<pk>/
    """

    http_method_names = ["get", "put", "patch", "delete", "head", "options"]
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        user = request.user
        if user.role == "admin" or user.is_staff:
            return get_object_or_404(Farm.objects.select_related("owner"), pk=pk)
        return get_object_or_404(Farm.objects.select_related("owner"), pk=pk, owner=user)

    def get(self, request, pk):
        farm = self.get_object(request, pk)
        return Response(FarmSerializer(farm).data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        farm = self.get_object(request, pk)
        serializer = FarmSerializer(farm, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        farm = self.get_object(request, pk)
        serializer = FarmSerializer(farm, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        farm = self.get_object(request, pk)
        farm.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)