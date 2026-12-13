from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    """Форма обзора. Автор и игра в неё не входят: их определяет сервер."""

    class Meta:
        model = Review
        fields = ["body", "recommended"]
        widgets = {
            "body": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "recommended": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
