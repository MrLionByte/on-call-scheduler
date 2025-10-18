from django.urls import path
from . import views

app_name = 'scheduling'

urlpatterns = [
    path('teams/<uuid:team_id>/slots/', views.SlotListView.as_view(), name='team_slots'),
    path('teams/<uuid:team_id>/slots/generate-month/', views.generate_monthly_slots, name='generate_monthly_slots'),
    path('teams/<uuid:team_id>/coverage/', views.team_coverage_view, name='team_coverage'),
    path('teams/<uuid:team_id>/roster/auto/', views.auto_roster_team, name='auto_roster_team')
]
