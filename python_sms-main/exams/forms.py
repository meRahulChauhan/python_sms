from django import forms
from django.core.validators import RegexValidator
from .models import Result
from student.models import Student, Subject_data
from home.models import Choice
from admin_.models import Exam

class ResultEntryForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['marks', 'attendance_status']  # केवल यही editable
        widgets = {
            'marks': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 200}),
            'attendance_status': forms.Select(attrs={'class': 'form-select'}),
        }
class BulkResultForm(forms.Form):
    def __init__(self, subjects, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for subj in subjects:
            # Marks field with regex validator
            self.fields[f'marks_{subj.pk}'] = forms.CharField(
                label=f"{subj.subject_name} Marks",
                required=True,
                widget=forms.TextInput(attrs={'class': 'form-control'}),
            )
            # Attendance dropdown (default Present)
            self.fields[f'attendance_{subj.pk}'] = forms.ChoiceField(
                label=f"{subj.subject_name} Attendance",
                choices=[('p', 'Present'), ('a', 'Absent')],
                initial='p',
                widget=forms.Select(attrs={'class': 'form-select'}),
            )

class AddMarksForClassForm(forms.Form):
    """Form to add marks for multiple students in a class"""
    exam = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Exam"
    )
    subject = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Subject"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from admin_.models import Exam as ExamModel
        self.fields['exam'].queryset = ExamModel.objects.all().order_by('-date')
        self.fields['subject'].queryset = Subject_data.objects.all().order_by('subject_name')

class StudentMarksForm(forms.Form):
    """Form to enter marks for individual students"""
    def __init__(self, students, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for student in students:
            # Marks field
            self.fields[f'marks_{student.pk}'] = forms.IntegerField(
                label=f"{student.name}",
                required=True,
                min_value=0,
                max_value=200,
                widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Marks'}),
            )
            # Attendance dropdown (default Present)
            self.fields[f'attendance_{student.pk}'] = forms.ChoiceField(
                label=f"{student.name} Attendance",
                choices=[('p', 'Present'), ('a', 'Absent')],
                initial='p',
                widget=forms.Select(attrs={'class': 'form-select'}),
            )

class StudentSelectionForm(forms.Form):
    """Form to select a student by class"""
    class_name = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'classSelect'}),
        label="Select Class",
        required=True
    )
    student = forms.ModelChoiceField(
        queryset=Student.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'studentSelect'}),
        label="Select Student",
        required=True
    )
    exam = forms.ModelChoiceField(
        queryset=Exam.objects.all().order_by('-date'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Exam",
        required=True
    )
    
    def __init__(self, *args, **kwargs):
        class_choices = kwargs.pop('class_choices', Choice.class_choice)
        super().__init__(*args, **kwargs)
        
        # Set class choices - convert dict to list of tuples
        if isinstance(class_choices, dict):
            class_choices = list(class_choices.items())
        self.fields['class_name'].choices = [('', '-- Select Class --')] + class_choices
        
        # Set initial student queryset (empty)
        self.fields['student'].queryset = Student.objects.none()


class SingleStudentMarksForm(forms.Form):
    """Form to enter marks for a single student's subjects"""
    exam = forms.ModelChoiceField(
        queryset=Exam.objects.all().order_by('-date'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Exam",
        required=True
    )
    
    def __init__(self, subjects, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Dynamically create fields for each subject
        for subject in subjects:
            # Get subject name based on model type
            subject_display = subject.subject if hasattr(subject, 'subject') else subject.subject_name
            
            # Marks field for this subject
            self.fields[f'marks_{subject.pk}'] = forms.IntegerField(
                label=f"{subject_display} - Marks",
                required=True,
                min_value=0,
                max_value=200,
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter marks (0-200)',
                    'step': '1'
                }),
            )
            
            # Attendance for this subject
            self.fields[f'attendance_{subject.pk}'] = forms.ChoiceField(
                label=f"{subject_display} - Attendance",
                choices=[('p', 'Present'), ('a', 'Absent')],
                initial='p',
                widget=forms.Select(attrs={'class': 'form-select'}),
            )


class BulkSubjectScheduleForm(forms.Form):
    """Form to add schedule for multiple subjects at once"""
    def __init__(self, subjects, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Create fields for each subject
        for subject in subjects:
            # Date field
            self.fields[f'date_{subject.pk}'] = forms.DateField(
                label=f"{subject.subject_name} - Date",
                widget=forms.DateInput(attrs={
                    'class': 'form-control',
                    'type': 'date'
                }),
                required=True
            )
            
            # Start time field
            self.fields[f'start_{subject.pk}'] = forms.TimeField(
                label=f"{subject.subject_name} - Start Time",
                widget=forms.TimeInput(attrs={
                    'class': 'form-control',
                    'type': 'time'
                }),
                required=True
            )
            
            # End time field
            self.fields[f'end_{subject.pk}'] = forms.TimeField(
                label=f"{subject.subject_name} - End Time",
                widget=forms.TimeInput(attrs={
                    'class': 'form-control',
                    'type': 'time'
                }),
                required=True
            )
            
            # Room field (optional)
            self.fields[f'room_{subject.pk}'] = forms.CharField(
                label=f"{subject.subject_name} - Room (Optional)",
                required=False,
                widget=forms.TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Room number'
                })
            )


