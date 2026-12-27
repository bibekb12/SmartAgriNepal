from django.urls import path

from .views import (
    CropDetailView,
    CropListCreateView,
    CropRequirementDetailView,
    CropRequirementListCreateView,
    RecommendationCreateView,
    RecommendationHistoryView,
)

urlpatterns = [
    path("", CropListCreateView.as_view(), name="crop-list-create"),
    path("<int:pk>/", CropDetailView.as_view(), name="crop-detail"),
    path("requirements/", CropRequirementListCreateView.as_view(), name="crop-requirement-list-create"),
    path("requirements/<int:pk>/", CropRequirementDetailView.as_view(), name="crop-requirement-detail"),
    path("recommendations/", RecommendationCreateView.as_view(), name="crop-recommendation-create"),
    path("recommendations/history/", RecommendationHistoryView.as_view(), name="crop-recommendation-history"),
]