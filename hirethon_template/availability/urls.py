from django.urls import path
from . import views

app_name = 'availability'

urlpatterns = [
    path('', views.availability_list, name='availability_list'),
]
