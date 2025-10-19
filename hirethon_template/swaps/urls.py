from django.urls import path
from . import views

app_name = 'swaps'

urlpatterns = [
    path('', views.SwapRequestListCreateView.as_view(), name='swap_list_create'),
    path('<uuid:pk>/', views.SwapRequestDetailView.as_view(), name='swap_detail'),
    path('<uuid:swap_id>/accept/', views.accept_swap, name='accept_swap'),
    path('<uuid:swap_id>/reject/', views.reject_swap, name='reject_swap'),
]
