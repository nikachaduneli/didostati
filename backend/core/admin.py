from django.conf import settings
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from . import config, models


def translated(model, field):
    """A list column showing `field` in the admin's active language (Georgian `<field>_ka` when filled in).

    Sorts by the English field; its header is the field's own label.
    """
    @admin.display(description=model._meta.get_field(field).verbose_name, ordering=field)
    def column(obj):
        return obj.tr(field)
    column.__name__ = f'{field}_translated'
    return column


@admin.register(models.Config)
class ConfigAdmin(admin.ModelAdmin):
    list_display = ('key', 'shown_value', 'default', 'description')
    search_fields = ('key',)

    @admin.display(description=_('value'))
    def shown_value(self, obj):
        return '••••••' if obj.key in config.SECRET_KEYS and obj.value else obj.value

    @admin.display(description=_('settings.py default'))
    def default(self, obj):
        value = getattr(settings, obj.key)
        return '••••••' if obj.key in config.SECRET_KEYS and value else value
