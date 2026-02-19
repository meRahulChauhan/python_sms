from django.db import models
from django.urls import reverse
from django.utils import timezone
from home.models import Choice
#from teacher.models import teacher
from admin_.models import EducationalBoard,EducationalYear        

class Student(models.Model):
    educational_Board_id = models.ForeignKey(EducationalBoard, on_delete=models.CASCADE)
    year = models.ForeignKey(EducationalYear, on_delete=models.CASCADE)
    student_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=64)
    class_name = models.CharField(max_length=5, choices=Choice.class_choice)
    email = models.CharField(max_length=64, unique=True)
    time = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=2, choices=Choice.status)

    class Meta:
        db_table = 'Student'
        ordering = ['name']

    def __str__(self):
        return f"{self.name}, Class-{self.class_name}, id-{self.student_id}, @-{self.email}"

class Subject(models.Model):
    student_id=models.ForeignKey(Student,on_delete=models.CASCADE)
    subject_id=models.AutoField(primary_key=True)
    subject=models.CharField(max_length=32,blank=False)
    def __str__(self):
        return f"{self.student_id} {self.subject}"
    class Meta:
        db_table='Subject'
        
class Subject_data(models.Model):  # Use exact name "Subject"
    SUBJECT_TYPE_CHOICES = [
        ('base', 'Base'),
        ('elective', 'Elective'),
        ('optional', 'Optional'),
    ]

    class_name = models.CharField(max_length=5)
    subject_name = models.CharField(max_length=100)
    subject_type = models.CharField(max_length=10, choices=SUBJECT_TYPE_CHOICES)
    max_marks = models.PositiveIntegerField(default=100)

    def __str__(self):
     return f"{self.subject_name} ({self.class_name}) - {self.subject_type}"

    class Meta:
        db_table = 'subject_data'  # Use new table name to avoid conflict
        unique_together = ('class_name', 'subject_name', 'subject_type')

class Attendence(models.Model):
    student_id=models.ForeignKey(Student,on_delete=models.CASCADE)
    attendance_date=models.DateTimeField(default=timezone.now)
    attendance_status=models.CharField(max_length=10,choices=Choice.attendance)
    def __str__(self):
        return f'{self.student_id},{self.attendance_date},{self.attendance_status}'
    class Meta:
        db_table='Attendence'

class StudentInfo(models.Model):
    student_id=models.ForeignKey(Student,on_delete=models.CASCADE)
    student_img=models.ImageField(blank=True)
    gender=models.CharField(max_length=1,choices=Choice.gender_choice)
    dob=models.DateField(null=True)
    gaurdian=models.CharField(max_length=64,null=True)
    address=models.CharField(max_length=64,null=True)
    city=models.CharField(max_length=64,null=True)
    district=models.CharField(max_length=64,null=True)
    postal_code=models.CharField(max_length=6,blank=True)
    state=models.CharField(max_length=64,null=True)
    country=models.CharField(max_length=64,null=True)
    def __str__(self):
        return f"{self.student_id}"
    class Meta:
        db_table='StudentInfo'
        ordering=['id']

class ParentInfo(models.Model):
    student_id=models.ForeignKey(Student,on_delete=models.CASCADE)
    mother_name=models.CharField(max_length=64,null=True)
    father_name=models.CharField(max_length=64,null=True)
    parent_phone=models.CharField(max_length=10,null=True)
    email=models.EmailField(max_length=64,primary_key=True)
    address=models.CharField(max_length=64,null=True)
    postal_code=models.CharField(max_length=6,null=True)
    city=models.CharField(max_length=64,null=True)
    district=models.CharField(max_length=64,null=True)
    country=models.CharField(max_length=64,null=True)
    class Meta:
        db_table='ParentInfo'
class Fee(models.Model):
    student_id=models.ForeignKey(Student,on_delete=models.CASCADE)
    fee=models.CharField(max_length=4,default='')
    submitted=models.CharField(max_length=4,default='')
    balance=models.CharField(max_length=4,default='')
    submission_date=models.DateTimeField(default=timezone.now)
    class Meta:
        db_table='fee'        
