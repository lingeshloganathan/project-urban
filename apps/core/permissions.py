"""
Custom permissions for the Urban Company Backend.
"""
from rest_framework.permissions import BasePermission


class IsUser(BasePermission):
    """
    Allows access only to users with 'user' role.
    """
    message = "You must be a registered user to perform this action."

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'user'
        )


class IsProfessional(BasePermission):
    """
    Allows access only to users with 'professional' role.
    """
    message = "You must be a registered professional to perform this action."

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'professional'
        )


class IsAdmin(BasePermission):
    """
    Allows access only to users with 'admin' role.
    """
    message = "You must be an admin to perform this action."

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'admin'
        )


class IsOwnerOrAdmin(BasePermission):
    """
    Allows access only to the owner of the object or admins.
    Expects the object to have a 'user' attribute.
    """
    message = "You do not have permission to access this resource."

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        
        # Check if object has 'user' attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # Check if object is the user itself
        return obj == request.user


class IsUserOrAdmin(BasePermission):
    """
    Allows access to both users and admins.
    """
    message = "You must be a registered user or admin."

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['user', 'admin']
        )


class IsUserOrProfessional(BasePermission):
    """
    Allows access to both users and professionals.
    """
    message = "You must be a registered user or professional."

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['user', 'professional']
        )


class IsVerifiedProfessional(BasePermission):
    """
    Allows access only to verified professionals.
    """
    message = "You must be a verified professional to perform this action."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if request.user.role != 'professional':
            return False
        
        # Check if professional profile exists and is verified
        return (
            hasattr(request.user, 'professional_profile') and 
            request.user.professional_profile.is_verified
        )
