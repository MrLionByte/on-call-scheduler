from django.conf import settings
from django.contrib import admin
from django.contrib.auth import admin as auth_admin
from django.contrib.auth import get_user_model, decorators
from django.utils.translation import gettext_lazy as _

from .forms import UserAdminChangeForm, UserAdminCreationForm
from .models import User

from hirethon_template.users.forms import UserAdminChangeForm, UserAdminCreationForm

User = get_user_model()

if settings.DJANGO_ADMIN_FORCE_ALLAUTH:
    # Force the `admin` sign in process to go through the `django-allauth` workflow:
    # https://django-allauth.readthedocs.io/en/stable/advanced.html#admin
    admin.site.login = decorators.login_required(admin.site.login)  # type: ignore[method-assign]


@admin.register(User)
class UserAdmin(auth_admin.UserAdmin):
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm
    
    # --- SIMPLIFIED FIELDSETS FOR EDITING (Existing User) ---
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal Info & Role"), {"fields": ("name", "role", "timezone")}), # 👈 Added 'role' and 'timezone'
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        # Removed 'Important dates' for brevity, but you can keep it
        (_("Important dates"), {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
    )
    
    # --- LIST DISPLAY (What you see in the change list) ---
    # Only showing essential data: email, name, role, and a quick check for superuser status
    list_display = ["email", "name", "role", "is_superuser", "is_staff"] 
    
    # --- FILTERS (For the sidebar) ---
    list_filter = ["is_staff", "is_superuser", "is_active", "role", "timezone"]

    search_fields = ["name", "email", "role"]
    ordering = ["id"]
    
    # --- FIELDSETS FOR CREATING A NEW USER ---
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                # Essential fields for creation, including the role
                "fields": ("email", "password", "password2", "name", "role"),
            },
        ),
    )
    
    # Make creation/update timestamps read-only
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')

