from django.urls import path
from .views import ProductListView, ProductDetailView, StoreListView, OrderListView

urlpatterns = [
    path('products/', ProductListView.as_view()),
    path('products/<int:pk>/', ProductDetailView.as_view()),
    path('stores/', StoreListView.as_view()),
    path('orders/', OrderListView.as_view()),
]
