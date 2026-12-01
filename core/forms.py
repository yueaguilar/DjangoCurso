from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ('title', 'description', 'priority', 'status', 'due_date')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Ej. Preparar presentación'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Añade notas o detalles…'}),
            'priority': forms.Select(),
            'status': forms.Select(),
            'due_date': forms.DateInput(attrs={'type': 'date'}),
        }