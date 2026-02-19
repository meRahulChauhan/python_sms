from django.urls import path
from . import views
app_name="teacher"
urlpatterns = [
    path('dashboard/teacher/',views.teacher_view,name='teacher_view')
]
