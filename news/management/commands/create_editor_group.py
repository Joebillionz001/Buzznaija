from django.apps import apps
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Creates an 'Editors' group with permissions to manage News articles"

    def handle(self, *args, **options):
        # Create the group
        group, created = Group.objects.get_or_create(name="Editors")
        if created:
            self.stdout.write(self.style.SUCCESS("Created 'Editors' group"))
        else:
            self.stdout.write("Group 'Editors' already exists")

        # Find the News app configuration
        try:
            news_config = apps.get_app_config("news")
        except LookupError:
            self.stderr.write(self.style.ERROR("News app not found!"))
            return

        # Gather permissions for all models in the News app
        permissions_to_add = []
        for model in news_config.get_models():
            content_type = ContentType.objects.get_for_model(model)
            # We want to give them Add, Change, Delete, and View permissions
            codenames = [
                f"{action}_{model._meta.model_name}"
                for action in ["add", "change", "delete", "view"]
            ]
            perms = Permission.objects.filter(
                content_type=content_type, codename__in=codenames
            )
            permissions_to_add.extend(perms)

        # Assign permissions to the group
        if permissions_to_add:
            group.permissions.add(*permissions_to_add)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully added {len(permissions_to_add)} permissions to the 'Editors' group."
                )
            )
        else:
            self.stdout.write(self.style.WARNING("No permissions found to add."))