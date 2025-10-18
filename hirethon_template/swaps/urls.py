from django.urls import path
from . import views

app_name = 'swaps'

urlpatterns = [
    path('', views.swap_list, name='swap_list'),
]
