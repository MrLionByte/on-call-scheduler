import logging
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import DetailView, RedirectView, UpdateView
from django.contrib.auth import login, logout

from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework.exceptions import ValidationError
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator


from hirethon_template.users.api.serializers import LoginSerializer, UserSerializer

User = get_user_model()
logger = logging.getLogger(__name__)

class UserDetailView(LoginRequiredMixin, DetailView):
    model = User
    slug_field = "id"
    slug_url_kwarg = "id"


user_detail_view = UserDetailView.as_view()


class UserUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = User
    fields = ["name"]
    success_message = _("Information successfully updated")

    def get_success_url(self):
        assert self.request.user.is_authenticated  # for mypy to know that the user is authenticated
        return self.request.user.get_absolute_url()

    def get_object(self):
        return self.request.user


user_update_view = UserUpdateView.as_view()


class UserRedirectView(LoginRequiredMixin, RedirectView):
    permanent = False

    def get_redirect_url(self):
        return reverse("users:detail", kwargs={"pk": self.request.user.pk})


user_redirect_view = UserRedirectView.as_view()


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    """
    Login for a user.
    
    Allows any user to login by providing the email and password.
    Returns a success message upon successful login.

    * `POST` - Login as user.
    
    Request Body:
    - email: User's email address (string, required)
    - password: User's password (string, required)
    
    Responses:
    - 200: User logged in successfully
    - 400: Bad request with error message
    - 403: If user is inactive (not approved)
    """
    
    permission_classes = (permissions.AllowAny,)
    
    def post(self, request):
        try:
            serializer = LoginSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            user = serializer.validated_data['user']
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            logger.info('Info', f'{user.name} logged in successfully')
            response = Response({
                'user': UserSerializer(self.request.user, context={'request': request}).data,
                "access": access_token,
            }, status=status.HTTP_200_OK)
            
            print("==> "+ str(refresh))
            response.set_cookie(
                key='refresh',
                value=str(refresh),
                httponly=True,
                secure=True, 
                samesite='None',
                max_age=86400,  # 1 day
            )
            
            response.set_cookie('ua', request.META.get('HTTP_USER_AGENT', ''))
            response.set_cookie('ip', request.META.get('REMOTE_ADDR', ''))
            print("Response => "+str(response))
            return response

        except ValidationError as ve:
            # Let DRF handle validation error properly (status 400)
            raise ve

        except Exception as e:
            print("error at :"+ str(e))
            logger.error("Unexpected error during login", extra={'data': str(e)})
            return Response({
                "error": "internal-error",
                "message": "An unexpected error occurred. Please try again later."
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)