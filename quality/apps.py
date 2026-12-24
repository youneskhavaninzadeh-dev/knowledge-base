from django.apps import AppConfig


class QualityConfig(AppConfig):
    name = "quality"
    verbose_name = "کیفیت و بازخورد"

    def ready(self):
        from . import signals  # noqa: F401
