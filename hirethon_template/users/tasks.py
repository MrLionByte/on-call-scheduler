from django.contrib.auth import get_user_model

from config import celery_app
from celery import shared_task


User = get_user_model()


@celery_app.task()
def get_users_count():
    """A pointless Celery task to demonstrate usage."""
    return User.objects.count()

@shared_task
def create_organization_and_team(user_id):
    """
    Background task to create an organization and its default team for an admin user.
    """
    from hirethon_template.organizations.models import Organization
    from hirethon_template.teams.models import Team

    try:
        print(user_id)

        user = User.objects.get(id=user_id)
        print(user)
        if user.role != 'admin':
            return f"Skipped: user {user.email} is not an admin"

        # Create organization
        organization = Organization.objects.create(
            name=f"{user.name}'s Organization",
            admin=user
        )

        # Create a default team
        Team.objects.create(
            name=f"{organization.name}'s Team",
            organization=organization
        )

        return f"Organization '{organization.name}' created successfully for {user.email}"

    except User.DoesNotExist:
        return f"Failed: User with id={user_id} does not exist"
    except Exception as e:
        return f"Error creating organization for user {user_id}: {str(e)}"