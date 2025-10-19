from django.conf import settings
from rest_framework.routers import DefaultRouter, SimpleRouter
from django.urls import path, include

from hirethon_template.users.api.views import UserViewSet

if settings.DEBUG:
    router = DefaultRouter()
else:
    router = SimpleRouter()

router.register("users", UserViewSet)

# Add custom API endpoints
urlpatterns = [
    # Include router URLs
    *router.urls,
    
    path("users/", include("hirethon_template.users.urls", namespace="users")),

    # Availability endpoints
    path('availability/', include('hirethon_template.availability.urls')),
    path('members/<uuid:member_id>/availability/', include('hirethon_template.availability.urls')),
    
    # Scheduling endpoints  
    path('teams/', include('hirethon_template.scheduling.urls')),
    path('slots/', include('hirethon_template.scheduling.urls')),
    
    # Swap endpoints
    path('swaps/', include('hirethon_template.swaps.urls')),
    
    # Alert endpoints
    path('alerts/', include('hirethon_template.alerts.urls')),
    
    # Organizations endpoints (already implemented in Phase 2)
    path('orgs/', include('hirethon_template.organizations.urls')),
]


app_name = "api"
