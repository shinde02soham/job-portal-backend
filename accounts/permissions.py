from rest_framework.permissions import BasePermission


class IsUser(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "USER"


class IsEmployer(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "EMPLOYER"


class IsAdmin(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "ADMIN"


class IsAuthenticatedUser(BasePermission):

    def has_permission(self, request, view):
        return request.user.is_authenticated