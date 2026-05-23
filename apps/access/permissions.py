from rest_framework.response import Response
from rest_framework import status


def require_authenticated(request):
    if request.user is None:
        return Response({'detail': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)
    return None


def require_admin(request):
    err = require_authenticated(request)
    if err:
        return err
    if not request.user.role or request.user.role.name != 'admin':
        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    return None


def check_permission(user, element_name: str, permission: str) -> bool:
    if user is None or not user.is_active:
        return False

    role = user.role
    if role is None:
        return False

    if role.name == 'admin':
        return True

    from .models import AccessRule
    try:
        rule = AccessRule.objects.select_related('element').get(
            role=role,
            element__name=element_name,
        )
    except AccessRule.DoesNotExist:
        return False

    return bool(getattr(rule, f'{permission}_permission', False))


def permission_required(element_name: str, permission: str):
    def decorator(view_func):
        def wrapper(self, request, *args, **kwargs):
            err = require_authenticated(request)
            if err:
                return err
            if not check_permission(request.user, element_name, permission):
                return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
            return view_func(self, request, *args, **kwargs)
        return wrapper
    return decorator
