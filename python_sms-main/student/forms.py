from django import forms
from .models import Student
from home.models import Choice

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = '__all__'
        

class StudentLookupForm(forms.Form):
    # Dynamically build choices from Choice.class_choice dict
    class_name = forms.ChoiceField(
        choices=[(key, value) for key, value in Choice.class_choice.items()],
        label="Class Name"
    )
    student_id = forms.IntegerField(label="Student ID")

