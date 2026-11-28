from django import forms
from django.utils.translation import gettext_lazy as _

class DiscountForm(forms.Form):
    discount_percentage = forms.IntegerField(
        min_value=0,
        max_value=100,
        label=_('Discount percentage (%)')
    )


class SwatchCheckboxes(forms.CheckboxSelectMultiple):
    """Checkboxes laid out as a grid, each showing the colour's swatch next to its name."""
    template_name = 'catalog/widgets/swatches.html'

    class Media:
        css = {'all': ('catalog/admin.css',)}


class ColorLabel(str):
    """A colour's name that also carries its hex code, for the swatch template."""

    def __new__(cls, name, hex):
        label = super().__new__(cls, name)
        label.hex = hex
        return label


class ColorChoiceField(forms.ModelMultipleChoiceField):
    widget = SwatchCheckboxes

    def label_from_instance(self, obj):
        return ColorLabel(obj.tr('name'), obj.hex)
