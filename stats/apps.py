from django.apps import AppConfig


class StatsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "stats"

    def ready(self):
        # Connect the signal handlers once Django has loaded every model.
        from . import signals  # noqa: F401
