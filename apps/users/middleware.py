from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from .tokens import decode_token
import jwt


class AuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.user = None

        header = request.META.get('HTTP_AUTHORIZATION', '')
        if not header.startswith('Bearer '):
            return

        token = header[len('Bearer '):]
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return
        except jwt.PyJWTError:
            return

        from .models import User, Session
        try:
            session = Session.objects.select_related('user').get(
                token=token,
                is_revoked=False,
                expires_at__gt=timezone.now(),
            )
        except Session.DoesNotExist:
            return

        user = session.user
        if not user.is_active:
            return

        request.user = user
