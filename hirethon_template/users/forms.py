from allauth.account.forms import SignupForm
from allauth.socialaccount.forms import SignupForm as SocialSignupForm
from django.contrib.auth import forms as admin_forms
from django.contrib.auth import get_user_model
from django.forms import EmailField
from django.utils.translation import gettext_lazy as _
from django import forms
from django.db import transaction
from hirethon_template.users.tasks import create_organization_and_team

User = get_user_model()


class UserAdminChangeForm(admin_forms.UserChangeForm):
    class Meta(admin_forms.UserChangeForm.Meta):
        model = User
        field_classes = {"email": EmailField}


class UserAdminCreationForm(admin_forms.UserCreationForm):
    """
    Form for User Creation in the Admin Area.
    To change user signup, see UserSignupForm and UserSocialSignupForm.
    """

    class Meta(admin_forms.UserCreationForm.Meta):
        model = User
        fields = ("email",)
        field_classes = {"email": EmailField}
        error_messages = {
            "email": {"unique": _("This email has already been taken.")},
        }


class UserSignupForm(SignupForm):
    """
    Form that will be rendered on a user sign up section/screen.
    Default fields will be added automatically.
    Check UserSocialSignupForm for accounts created from social.
    """
    ROLE_CHOICES = User.ROLE_CHOICES
    
    name = forms.CharField(max_length=255)
    role = forms.ChoiceField(
            choices=ROLE_CHOICES, 
            required=True,
            widget=forms.Select(attrs={'placeholder': _('Role')})
        )

    def save(self, request):
        user = super().save(request) 
        user.name = self.cleaned_data['name']
        user.role = self.cleaned_data['role']
        user.save()
        
        # Auto-create organization for admins
        if user.role == 'admin':
            transaction.on_commit(lambda: create_organization_and_team.delay(user.id))
        return user

class UserSocialSignupForm(SocialSignupForm):
    """
    Renders the form when user has signed up using social accounts.
    Default fields will be added automatically.
    See UserSignupForm otherwise.
    """
