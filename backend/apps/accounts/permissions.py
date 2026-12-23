from rest_framework.permissions import BasePermission


class IsFarmer(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.role == "farmer")


class IsVerifiedExpert(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(
            u
            and u.is_authenticated
            and u.role == "expert"
            and getattr(u, "is_verified_expert", False)
        )


class IsAdminUserRole(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and (u.role == "admin" or u.is_staff))


class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        u = request.user
        if not u or not u.is_authenticated:
            return False
        if u.role == "admin" or u.is_staff:
            return True
        if obj == u:
            return True
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "farmer_id", None)
        return owner_id == u.id