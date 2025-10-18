from django.test import TestCase
from .models import Organization


class OrganizationModelTest(TestCase):
    def setUp(self):
        self.organization = Organization.objects.create(
            name="Test Organization",
            description="A test organization"
        )

    def test_organization_creation(self):
        self.assertEqual(self.organization.name, "Test Organization")
        self.assertEqual(self.organization.description, "A test organization")
        self.assertTrue(self.organization.created_at)
        self.assertTrue(self.organization.updated_at)

    def test_organization_str(self):
        self.assertEqual(str(self.organization), "Test Organization")
