from django.urls import path
from .views import (
    AdListView, AdDetailView, AdCreateView, ResponseCreateView,
    DashboardListView, accept_response, delete_response, RegisterView, verify_code_view
)

urlpatterns = [
    path('', AdListView.as_view(), name='index'),
    path('ad/<int:pk>/', AdDetailView.as_view(), name='ad_detail'),
    path('ad/<int:pk>/response/', ResponseCreateView.as_view(), name='response_create'),
    path('dashboard/', DashboardListView.as_view(), name='dashboard'),
    path('response/<int:pk>/accept/', accept_response, name='accept_response'),
    path('response/<int:pk>/delete/', delete_response, name='delete_response'),
    path('register/', RegisterView.as_view(), name='register'),
    path('verify/<int:user_id>/', verify_code_view, name='verify_code'),
]


