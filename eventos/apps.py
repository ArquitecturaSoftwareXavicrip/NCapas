import sys
from django.apps import AppConfig


def _patch_django42_basecontext_for_py314():
    """Compatibilidad de Django 4.2 BaseContext.__copy__ bajo Python 3.14+."""
    if sys.version_info < (3, 14):
        return
    from django.template.context import BaseContext

    def _base_context_copy(self):
        duplicate = object.__new__(type(self))
        duplicate.__dict__.update(self.__dict__)
        duplicate.dicts = self.dicts[:]
        return duplicate

    BaseContext.__copy__ = _base_context_copy


class EventosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'eventos'

    def ready(self):
        _patch_django42_basecontext_for_py314()
