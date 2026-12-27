from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdminUserRole

from .models import Crop, CropRecommendation, CropRequirement
from .serializers import (
    CropRecommendationSerializer,
    CropRequirementSerializer,
    CropSerializer,
    RecommendationRequestSerializer,
)
from .services.recommender import recommend_crops


class CropListCreateView(APIView):
    """
    Allowed methods: GET (public), POST (admin only)
    """

    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get(self, request):
        qs = Crop.objects.prefetch_related("requirements")
        if season := request.query_params.get("season"):
            qs = qs.filter(season__iexact=season.strip())
        if category := request.query_params.get("category"):
            qs = qs.filter(category__icontains=category.strip())
        if search := request.query_params.get("q"):
            qs = qs.filter(name__icontains=search.strip())
        if request.query_params.get("include_inactive") != "true":
            qs = qs.filter(is_active=True)

        serializer = CropSerializer(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CropSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        crop = serializer.save()
        return Response(CropSerializer(crop).data, status=status.HTTP_201_CREATED)


class CropDetailView(APIView):
    """
    Allowed methods: GET (public), PUT/PATCH/DELETE (admin only)
    """

    http_method_names = ["get", "put", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get_object(self, pk):
        return get_object_or_404(Crop.objects.prefetch_related("requirements"), pk=pk)

    def get(self, request, pk):
        crop = self.get_object(pk)
        return Response(CropSerializer(crop).data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        crop = self.get_object(pk)
        serializer = CropSerializer(crop, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        crop = self.get_object(pk)
        serializer = CropSerializer(crop, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        crop = self.get_object(pk)
        crop.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CropRequirementListCreateView(APIView):
    """
    Allowed methods: GET (public), POST (admin only)
    """

    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get(self, request):
        qs = CropRequirement.objects.select_related("crop")
        if crop_id := request.query_params.get("crop"):
            qs = qs.filter(crop_id=crop_id)
        return Response(CropRequirementSerializer(qs, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CropRequirementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        req = serializer.save()
        return Response(CropRequirementSerializer(req).data, status=status.HTTP_201_CREATED)


class CropRequirementDetailView(APIView):
    """
    Allowed methods: GET (public), PUT/PATCH/DELETE (admin only)
    """

    http_method_names = ["get", "put", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsAdminUserRole()]

    def get_object(self, pk):
        return get_object_or_404(CropRequirement.objects.select_related("crop"), pk=pk)

    def get(self, request, pk):
        req = self.get_object(pk)
        return Response(CropRequirementSerializer(req).data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        req = self.get_object(pk)
        serializer = CropRequirementSerializer(req, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk):
        req = self.get_object(pk)
        serializer = CropRequirementSerializer(req, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        req = self.get_object(pk)
        req.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RecommendationCreateView(APIView):
    """
    Allowed methods: POST (authenticated)
    """

    http_method_names = ["post", "head", "options"]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = RecommendationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        records = recommend_crops(
            user=request.user,
            farm_id=data.get("farm_id"),
            soil_type=data["soil_type"],
            soil_ph=data["soil_ph"],
            season=data["season"],
            irrigation=data["irrigation"],
        )
        return Response(
            {"recommendations": CropRecommendationSerializer(records, many=True).data},
            status=status.HTTP_200_OK,
        )


class RecommendationHistoryView(ListAPIView):
    """
    Allowed methods: GET (authenticated)
    """

    http_method_names = ["get", "head", "options"]
    permission_classes = [IsAuthenticated]
    serializer_class = CropRecommendationSerializer

    def get_queryset(self):
        return CropRecommendation.objects.filter(user=self.request.user).select_related("crop")