from django.urls import path
from . import views

app_name = 'organizations'

urlpatterns = [
    path('', views.OrganizationListCreateView.as_view(), name='organization_list'),
    path('<uuid:org_id>/invite/', views.invite_member, name='invite_member'),
    path('invitations/<uuid:invitation_id>/accept/', views.accept_invitation, name='accept_invitation'),
    path('my-invitations/', views.my_invitations, name='my_invitations'),
]
