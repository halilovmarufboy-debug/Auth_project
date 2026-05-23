from django.urls import path
from .views import (
    RoleListView, RoleDetailView,
    BusinessElementListView,
    AccessRuleListView, AccessRuleDetailView,
    AssignRoleView,
)

urlpatterns = [
    path('roles/', RoleListView.as_view()),
    path('roles/<int:pk>/', RoleDetailView.as_view()),
    path('elements/', BusinessElementListView.as_view()),
    path('rules/', AccessRuleListView.as_view()),
    path('rules/<int:pk>/', AccessRuleDetailView.as_view()),
    path('assign-role/', AssignRoleView.as_view()),
]
