# backend/apps/community/urls.py
from django.urls import path

from .views import (
    ConsultationAnswerCreateView,
    ConsultationQueryDetailView,
    ConsultationQueryListCreateView,
)

urlpatterns = [
    path("queries/", ConsultationQueryListCreateView.as_view(), name="consultation-query-list-create"),
    path("queries/<int:pk>/", ConsultationQueryDetailView.as_view(), name="consultation-query-detail"),
    path("queries/<int:pk>/answers/", ConsultationAnswerCreateView.as_view(), name="consultation-answer-create"),
]