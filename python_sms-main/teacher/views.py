from django.http import JsonResponse
from django.shortcuts import render
from .models import teacher
import re 
def teacher_view(request):
    Teacher=teacher.objects.all()
    context={
        'teacher':Teacher
    }
    return render(request,'teacher/teacher_view.html',context) 
