from django.conf import settings
from django.utils import timezone
from datetime import timedelta

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Session
from .serializers import RegisterSerializer, LoginSerializer, UserProfileSerializer, UpdateProfileSerializer
from .tokens import issue_token
from apps.access.permissions import require_authenticated


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        return Response(UserProfileSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data['user']
        ttl = settings.JWT_ACCESS_TTL_SECONDS
        token = issue_token(user.id, ttl)

        Session.objects.create(
            user=user,
            token=token,
            expires_at=timezone.now() + timedelta(seconds=ttl),
        )

        return Response({'access_token': token, 'token_type': 'Bearer'})


class LogoutView(APIView):
    def post(self, request):
        err = require_authenticated(request)
        if err:
            return err

        header = request.META.get('HTTP_AUTHORIZATION', '')
        token = header[len('Bearer '):]
        Session.objects.filter(user=request.user, token=token).update(is_revoked=True)
        return Response({'detail': 'Logged out successfully.'})


class MeView(APIView):
    def get(self, request):
        err = require_authenticated(request)
        if err:
            return err
        return Response(UserProfileSerializer(request.user).data)

    def patch(self, request):
        err = require_authenticated(request)
        if err:
            return err

        serializer = UpdateProfileSerializer(request.user, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(UserProfileSerializer(request.user).data)

    def delete(self, request):
        err = require_authenticated(request)
        if err:
            return err

        user = request.user
        user.is_active = False
        user.save(update_fields=['is_active'])

        header = request.META.get('HTTP_AUTHORIZATION', '')
        token = header[len('Bearer '):]
        Session.objects.filter(user=user, token=token).update(is_revoked=True)

        return Response({'detail': 'Account deactivated.'})
