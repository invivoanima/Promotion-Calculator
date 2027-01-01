from django.apps import AppConfig


class CalcConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'calc'

    def ready(self):
        from . import checks  # noqa: F401
        from django.db.models import fields

        # Django 6.1의 영어 기본 문구 대신 기존 빈 항목 표시를 유지한다.
        fields.BLANK_CHOICE_LABEL = '---------'
