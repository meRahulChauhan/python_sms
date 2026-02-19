# exams/models.py

from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from home.models import Choice
from student.models import Student, Subject_data,Subject
from admin_.models import Exam


class AdmitCard(models.Model):
    exam_id = models.ForeignKey(Exam, on_delete=models.CASCADE, db_column='exam_id_id')
    student_id = models.ForeignKey(Student, on_delete=models.CASCADE, db_column='student_id_id')

    class Meta:
        db_table = 'AdmitCard'
        unique_together = ('exam_id', 'student_id')

    def __str__(self):
        return f"Admit Card: {self.student_id.name} for {self.exam_id.name}"
    
class Result(models.Model):
    exam_id = models.ForeignKey(Exam, on_delete=models.CASCADE, db_column='exam_id_id')
    student_id = models.ForeignKey(Student, on_delete=models.CASCADE, db_column='student_id_id')
    subject_id = models.ForeignKey(Subject, on_delete=models.CASCADE, db_column='subject_id_id')  # ForeignKey to Subject model
    attendance_status = models.CharField(max_length=10, choices=Choice.attendance, default='p')
    marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(200)])

    class Meta:
        db_table = 'Result'
        unique_together = ('exam_id', 'subject_id', 'student_id')
        verbose_name = 'Result'
        verbose_name_plural = 'Results'

    def __str__(self):
        absent = " (Absent)" if self.attendance_status == 'a' else ""
        return f"{self.student_id.name} - {self.subject_id.subject}: {self.marks}{absent}"

class SubjectSchedule(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='subject_schedules')
    subject = models.ForeignKey(Subject_data, on_delete=models.CASCADE) 
    exam_date = models.DateField(help_text="Date when this subject exam will be held")
    start_time = models.TimeField(help_text="Start time")
    end_time = models.TimeField(help_text="End time")
    room = models.CharField(max_length=50, blank=True, help_text="Exam room (optional)")

    class Meta:
        db_table = 'SubjectSchedule'
        unique_together = ('exam', 'subject')
        ordering = ['exam_date', 'start_time']

    def __str__(self):
        return f"{self.subject.subject_name} ({self.subject.class_name}) - {self.exam.name} on {self.exam_date}"
