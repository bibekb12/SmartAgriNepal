from django.urls import path

from .views import (
    AdminUserListView,
    AdminUserVerifyExpertView,
    ExpertProfileView,
    FarmerProfileView,
    LoginView,
    LogoutView,
    MeView,
    RefreshTokenView,
    RegisterView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="accounts-register"),
    path("login/", LoginView.as_view(), name="accounts-login"),
    path("token/refresh/", RefreshTokenView.as_view(), name="accounts-token-refresh"),
    path("logout/", LogoutView.as_view(), name="accounts-logout"),
    path("me/", MeView.as_view(), name="accounts-me"),
    path("profile/farmer/", FarmerProfileView.as_view(), name="accounts-farmer-profile"),
    path("profile/expert/", ExpertProfileView.as_view(), name="accounts-expert-profile"),
    path("admin/users/", AdminUserListView.as_view(), name="accounts-admin-users"),
    path(
        "admin/users/<int:pk>/verify-expert/",
        AdminUserVerifyExpertView.as_view(),
        name="accounts-admin-verify-expert",
    ),
]