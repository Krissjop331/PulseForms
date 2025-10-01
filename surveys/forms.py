from django import forms
from .models import Question, Choice

class SurveyForm(forms.Form):
    def __init__(self, *args, **kwargs):
        questions = kwargs.pop('questions')
        super().__init__(*args, **kwargs)

        for question in questions:
            if question.question_type == 'text':
                self.fields[f"question_{question.id}"] = forms.CharField(
                    label=question.text, 
                    required=question.is_required,
                    widget=forms.Textarea(attrs={
                        'rows': 3, 
                        'class': 'w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500',
                        'placeholder': 'Введите ваш ответ здесь...'
                    })
                )
            elif question.question_type == 'single':
                self.fields[f"question_{question.id}"] = forms.ModelChoiceField(
                    queryset=question.choices.all(), 
                    label=question.text, 
                    required=question.is_required,
                    widget=forms.RadioSelect(attrs={
                        'class': 'mt-0.5 focus:ring-blue-500 h-4 w-4 text-blue-600 border-gray-300'
                    })
                )
            elif question.question_type == 'multiple':
                self.fields[f"question_{question.id}"] = forms.ModelMultipleChoiceField(
                    queryset=question.choices.all(),
                    label=question.text,
                    required=question.is_required,
                    widget=forms.CheckboxSelectMultiple(attrs={
                        'class': 'mt-0.5 focus:ring-blue-500 h-4 w-4 text-blue-600 rounded border-gray-300'
                    })
                )