from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('events/', views.analytics_events, name='analytics_events'),
    path('reports/', views.analytics_reports, name='analytics_reports'),
]
