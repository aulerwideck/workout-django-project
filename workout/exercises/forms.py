from django import forms
from .models import Exercise

class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = ['name', 'category', 'muscle_group', 'equipment', 'description', 'video_url']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}
