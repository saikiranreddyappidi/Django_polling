# polls/management/commands/setup_roles.py
# (create polls/management/__init__.py and polls/management/commands/__init__.py too)
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# Define roles and their associated permissions
""" When we created a new model, 
Django automatically created permissions for it. 
The permissions are named in the format: <action>_<modelname>, 
where <action> is one of add, change, delete, or view.
"""

ROLES = {
    "Voters": ["add_vote", "view_question"],
    "Creators": ["add_question", "add_choice", "view_question"],
}

class Command(BaseCommand):
    help = "Create role groups and assign permissions"

    def handle(self, *args, **options):
        for role, codenames in ROLES.items():
            group, _ = Group.objects.get_or_create(name=role)
            perms = Permission.objects.filter(
                content_type__app_label="voters", codename__in=codenames
            )
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f"{role}: {[p.codename for p in perms]}"))