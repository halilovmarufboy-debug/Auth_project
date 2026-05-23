from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Role, BusinessElement, AccessRule
from .serializers import RoleSerializer, BusinessElementSerializer, AccessRuleSerializer, AccessRuleWriteSerializer
from .permissions import require_admin


class RoleListView(APIView):
    def get(self, request):
        err = require_admin(request)
        if err:
            return err
        return Response(RoleSerializer(Role.objects.all(), many=True).data)

    def post(self, request):
        err = require_admin(request)
        if err:
            return err
        serializer = RoleSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class RoleDetailView(APIView):
    def _get_object(self, pk):
        try:
            return Role.objects.get(pk=pk)
        except Role.DoesNotExist:
            return None

    def get(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        role = self._get_object(pk)
        if not role:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(RoleSerializer(role).data)

    def patch(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        role = self._get_object(pk)
        if not role:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = RoleSerializer(role, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        role = self._get_object(pk)
        if not role:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        role.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BusinessElementListView(APIView):
    def get(self, request):
        err = require_admin(request)
        if err:
            return err
        return Response(BusinessElementSerializer(BusinessElement.objects.all(), many=True).data)

    def post(self, request):
        err = require_admin(request)
        if err:
            return err
        serializer = BusinessElementSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AccessRuleListView(APIView):
    def get(self, request):
        err = require_admin(request)
        if err:
            return err
        rules = AccessRule.objects.select_related('role', 'element').all()
        return Response(AccessRuleSerializer(rules, many=True).data)

    def post(self, request):
        err = require_admin(request)
        if err:
            return err
        serializer = AccessRuleWriteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        rule = serializer.save()
        return Response(AccessRuleSerializer(rule).data, status=status.HTTP_201_CREATED)


class AccessRuleDetailView(APIView):
    def _get_object(self, pk):
        try:
            return AccessRule.objects.select_related('role', 'element').get(pk=pk)
        except AccessRule.DoesNotExist:
            return None

    def get(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        rule = self._get_object(pk)
        if not rule:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(AccessRuleSerializer(rule).data)

    def patch(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        rule = self._get_object(pk)
        if not rule:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = AccessRuleWriteSerializer(rule, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        rule = serializer.save()
        return Response(AccessRuleSerializer(rule).data)

    def delete(self, request, pk):
        err = require_admin(request)
        if err:
            return err
        rule = self._get_object(pk)
        if not rule:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        rule.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class AssignRoleView(APIView):
    def post(self, request):
        err = require_admin(request)
        if err:
            return err

        user_id = request.data.get('user_id')
        role_id = request.data.get('role_id')

        from apps.users.models import User
        try:
            user = User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if role_id is None:
            user.role = None
        else:
            try:
                role = Role.objects.get(pk=role_id)
            except Role.DoesNotExist:
                return Response({'detail': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)
            user.role = role

        user.save(update_fields=['role'])
        from apps.users.serializers import UserProfileSerializer
        return Response(UserProfileSerializer(user).data)
