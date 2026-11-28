from django import forms
from django.utils.translation import gettext_lazy as _

class DiscountForm(forms.Form):
    discount_percentage = forms.IntegerField(
        min_value=0,
        max_value=100,
        label=_('Discount percentage (%)')
    )
