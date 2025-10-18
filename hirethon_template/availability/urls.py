from django.urls import path
from . import views

app_name = 'availability'

urlpatterns = [
    path('', views.AvailabilityListCreateView.as_view(), name='availability_list'),
    path('<uuid:pk>/', views.AvailabilityDetailView.as_view(), name='availability_detail'),
    path('members/<uuid:member_id>/availability/', views.member_availability_list, name='member_availability_list'),
]
