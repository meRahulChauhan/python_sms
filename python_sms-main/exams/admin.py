from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from .models import AdmitCard, Result, SubjectSchedule
from student.models import Subject_data   # ✅ use Subject_data instead of Subject


@admin.register(AdmitCard)
class AdmitCardAdmin(admin.ModelAdmin):
    list_display = ('student_link', 'exam_link')
    list_filter = ('exam_id__name', 'exam_id__date')
    search_fields = ('student_id__name', 'student_id__email', 'exam_id__name')
    autocomplete_fields = ('student_id', 'exam_id')

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('student_id', 'exam_id')

    def student_link(self, obj):
        if not obj:
            return "-"
        url = reverse('admin:student_student_change', args=[obj.student_id.pk])
        return format_html('<a href="{}">{}</a>', url, obj.student_id.name)
    student_link.short_description = 'Student'

    def exam_link(self, obj):
        if not obj:
            return "-"
        url = reverse('admin:admin__exam_change', args=[obj.exam_id.pk])
        return format_html('<a href="{}">{}</a>', url, obj.exam_id.name)
    exam_link.short_description = 'Exam'


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ('student_link', 'exam_link', 'subject_display', 'marks', 'attendance_status')
    list_filter = ('exam_id__name', 'exam_id__date', 'attendance_status')
    search_fields = ('student_id__name', 'student_id__email', 'subject_id__subject_name', 'exam_id__name')
    autocomplete_fields = ('exam_id', 'student_id')
    fields = ('exam_id', 'student_id', 'subject_id', 'attendance_status', 'marks')

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('student_id', 'exam_id', 'subject_id')

    def student_link(self, obj):
        if not obj:
            return "-"
        url = reverse('admin:student_student_change', args=[obj.student_id.pk])
        return format_html('<a href="{}">{}</a>', url, obj.student_id.name)
    student_link.short_description = 'Student'

    def exam_link(self, obj):
        if not obj:
            return "-"
        url = reverse('admin:admin__exam_change', args=[obj.exam_id.pk])
        return format_html('<a href="{}">{}</a>', url, obj.exam_id.name)
    exam_link.short_description = 'Exam'

    def subject_display(self, obj):
        return f"{obj.subject_id.subject_name} ({obj.subject_id.class_name})" if obj and obj.subject_id else "-"
    subject_display.short_description = 'Subject'

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "subject_id":
            if request.path.endswith('/add/'):
                student_id = request.GET.get('student_id') or request.POST.get('student_id')
                if student_id:
                    kwargs["queryset"] = Subject_data.objects.filter(student_id_id=student_id).order_by('subject_name')
                else:
                    kwargs["queryset"] = Subject_data.objects.none()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('add/<int:student_id>/', self.admin_site.admin_view(self.add_result_for_student),
                 name='exams_result_add_for_student'),
        ]
        return custom_urls + urls

    def add_result_for_student(self, request, student_id):
        from django.shortcuts import redirect
        return redirect(f"{reverse('admin:exams_result_add')}?student_id={student_id}")


@admin.register(SubjectSchedule)
class SubjectScheduleAdmin(admin.ModelAdmin):
    list_display = ('exam', 'subject_display', 'exam_date', 'start_time', 'end_time', 'room')
    list_filter = ('exam__name', 'exam_date')
    search_fields = ('subject__subject_name', 'subject__class_name', 'exam__name')
    autocomplete_fields = ('exam', 'subject')

    def subject_display(self, obj):
        return f"{obj.subject.subject_name} ({obj.subject.class_name})"
    subject_display.short_description = 'Subject'
