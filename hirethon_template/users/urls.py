from django.urls import path
from django.views.decorators.csrf import csrf_exempt

from hirethon_template.users.views import (
    user_detail_view,
    user_redirect_view,
    user_update_view,
    LoginView
)

app_name = "users"
urlpatterns = [
    path("~redirect/", view=user_redirect_view, name="redirect"),
    path("~update/", view=user_update_view, name="update"),
    path("<int:pk>/", view=user_detail_view, name="detail"),

    path('login/', csrf_exempt(LoginView.as_view()), name='login'),
]
