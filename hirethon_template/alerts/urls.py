from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.AlertListView.as_view(), name='alert_list'),
    path('<uuid:pk>/', views.AlertDetailView.as_view(), name='alert_detail'),
    path('<uuid:alert_id>/resolve/', views.resolve_alert, name='resolve_alert'),
    path('teams/<uuid:team_id>/summary/', views.team_alerts_summary, name='team_alerts_summary'),
]
