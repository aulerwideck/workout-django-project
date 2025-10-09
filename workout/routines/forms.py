# routines/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Routine, RoutineExercise, WeekDay

class RoutineForm(forms.ModelForm):
    # checkboxes para os dias
    days = forms.MultipleChoiceField(
        choices=[(c.value, c.label) for c in WeekDay],
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Dias",
    )

    class Meta:
        model = Routine
        fields = ["name", "description", "days", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # quando editar, pré-seleciona os dias existentes
        if self.instance and self.instance.pk:
            self.initial["days"] = self.instance.days_list

    def clean_days(self):
        # sempre retorna lista de strings
        return list(self.cleaned_data.get("days") or [])

    def save(self, commit=True):
        instance = super().save(commit=False)
        # transforma lista -> "Segunda,Quarta"
        instance.set_days_from_list(self.cleaned_data.get("days"))
        if commit:
            instance.save()
        return instance

class RoutineExerciseForm(forms.ModelForm):
    class Meta:
        model = RoutineExercise
        fields = ["exercise", "sets", "reps", "rest", "notes", "order"]
        widgets = {
            "exercise": forms.Select(attrs={"class": "form-control"}),
            "sets": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "reps": forms.TextInput(attrs={"class": "form-control", "placeholder": 'ex.: "10-12" ou "30s"'}),
            "rest": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "order": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }

RoutineExerciseFormSet = inlineformset_factory(
    parent_model=Routine,
    model=RoutineExercise,
    form=RoutineExerciseForm,
    extra=0,
    can_delete=True,
)
