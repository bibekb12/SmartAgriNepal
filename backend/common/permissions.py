from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.isauthenticated and getattr(u, "role", None)=="ADMIN")


class IsVerifiedExpert(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return bool(u 
                    and u.isauthenticated 
                    and getattr(u, "role", None)=="EXPERT" 
                    and getattr(u, "is_verified", False)
                    )

class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        u = request.user
        if not u or not u.is_authenticated:
            return False
        if getattr(u, "role", None) == "ADMIN":
            return True
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "farmer_id", None)
        return owner_id == u.id

class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
       if request.method in SAFE_METHODS:
           return True
       return IsAdmin().has_permission(request, view)