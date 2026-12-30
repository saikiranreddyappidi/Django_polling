from django.apps import AppConfig


class VotersConfig(AppConfig):
    name = 'voters'

    def ready(self):
        from . import signals
