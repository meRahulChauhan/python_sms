# exams/urls.py
from django.urls import path
from . import views

app_name = 'exams'
urlpatterns = [
    path('result/report/<int:student_id>/', views.student_result_report, name='student_result_report'),
    path('result/report/<int:student_id>/<int:exam_id>/', views.student_result_report, name='student_result_report_exam'),
    path('result/list/', views.result_list, name='result_list'),
    path('admitcard/generate/', views.generate_admit_cards, name='generate_admit_cards'),
    path('admitcard/choose-class/', views.choose_class_for_view_admit_card, name='choose_class_for_view_admit_card'),
    path('admitcards/view/<int:student_id>/<int:exam_id>/', views.view_admit_card, name='view_admit_card'),

    # Schedule URLs
    path('subjectschedule/choose-class/', views.choose_class_for_schedule, name='choose_class_for_schedule'),
    path('subjectschedule/add/<str:class_name>/', views.add_subject_schedule, name='add_subject_schedule'),

    path('results/add/', views.add_result, name='add_result'),
    path('results/', views.result_list, name='result_list'),  
    path('results/<int:pk>/', views.result_detail, name='result_detail'),
    path('results/add_bulk/<int:student_id>/<int:exam_id>/', views.add_bulk_result, name='add_bulk_result'),
    
    # Add marks for related students (multiple students at once)
    path('marks/choose/', views.choose_exam_subject_for_marks, name='choose_exam_subject_for_marks'),
    path('marks/add/<int:exam_id>/<int:subject_id>/<str:class_name>/', views.add_marks_for_related_students, name='add_marks_for_related_students'),
    
    # Add marks for individual student
    path('marks/entry/', views.student_marks_entry, name='student_marks_entry'),
    path('marks/get-students/', views.get_students_by_class, name='get_students_by_class'),
    path('marks/add-student/<int:student_id>/<int:exam_id>/', views.add_marks_for_student, name='add_marks_for_student'),
    path('marks/delete-student/<int:student_id>/<int:exam_id>/', views.delete_student_results, name='delete_student_results'),
]
