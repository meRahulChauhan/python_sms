from home.models import Choice
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from student.models import Student, Subject, Subject_data
from student.views import StudentInfo,ParentInfo
from .models import Exam, Result, AdmitCard, SubjectSchedule  
from django.contrib.admin.views.decorators import staff_member_required
from .forms import ResultEntryForm, BulkResultForm, AddMarksForClassForm, StudentMarksForm, StudentSelectionForm, SingleStudentMarksForm, BulkSubjectScheduleForm
from admin_.models import Exam as ExamModel
from django.http import JsonResponse
from django.views.decorators.http import require_POST

@staff_member_required
def add_result(request):
    student_id = request.GET.get('student')
    exam_id = request.GET.get('exam')
    subject_id = request.GET.get('subject')

    # raise error if parameter is not okay ir wrong
    if not student_id or not exam_id or not subject_id:
        messages.error(request, "Invalid request. Student, exam, and subject must be provided.")
        return redirect('exams:result_list')

    student = get_object_or_404(Student, pk=student_id)
    exam = get_object_or_404(Exam, pk=exam_id)
    subject = get_object_or_404(Subject_data, pk=subject_id)

    existing = Result.objects.filter(exam_id=exam, student_id=student, subject_id=subject).first()

    if request.method == 'POST':
        form = ResultEntryForm(request.POST, instance=existing)
        if form.is_valid():
            result = form.save(commit=False)
            result.exam_id = exam
            result.student_id = student
            result.subject_id = subject
            result.save()
            messages.success(request, "Result saved successfully!")
            return redirect('exams:student_result_report', student_id=student.pk, exam_id=exam.pk)
    else:
        form = ResultEntryForm(instance=existing)

    return render(request, 'exams/add_result.html', {
        'form': form,
        'student': student,
        'exam': exam,
        'subject': subject,
    })

from django import forms
from .models import Result

@staff_member_required
class ResultEntryForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['marks', 'attendance_status']  # केवल यही editable
        widgets = {
            'marks': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 200}),
            'attendance_status': forms.Select(attrs={'class': 'form-select'}),
        }

@staff_member_required
def add_bulk_result(request, student_id, exam_id):
    student = get_object_or_404(Student, pk=student_id)
    exam = get_object_or_404(Exam, pk=exam_id)

    class_students = Student.objects.filter(class_name=student.class_name)
    if not class_students.exists():
        messages.warning(request, f"No students found in class {student.class_name}.")
        return redirect('exams:result_list')

    subjects = Subject_data.objects.filter(class_name=student.class_name).order_by('subject_name')
    form = BulkResultForm(subjects, request.POST or None)

    if request.method == 'POST' and form.is_valid():
        for subj in subjects:
            marks_val = int(form.cleaned_data[f'marks_{subj.pk}'])
            attendance_val = form.cleaned_data[f'attendance_{subj.pk}']

            Result.objects.update_or_create(
                exam_id=exam,
                student_id=student,
                subject_id=subj,
                defaults={
                    'marks': marks_val,
                    'attendance_status': attendance_val,
                }
            )
        messages.success(request, "All subject results saved successfully!")
        return redirect('exams:student_result_report', student_id=student.pk, exam_id=exam.pk)

    return render(request, 'exams/add_bulk_result.html', {
        'student': student,
        'exam': exam,
        'form': form,
        'subjects': subjects,
    })

def student_result_report(request, student_id, exam_id=None):
    student = get_object_or_404(Student, pk=student_id)

    if exam_id:
        exam = get_object_or_404(Exam, pk=exam_id)
    else:
        exam = Exam.objects.order_by('-date').first()
        if not exam:
            messages.error(request, "No exams have been created yet.")
            return render(request, 'exams/no_exam.html', {'student': student})

    student_subjects = Subject.objects.filter(student_id_id=student.pk).order_by('subject')

    result_data = []
    total_obtained = 0
    # compute total_max from Subject_data max_marks for subjects the student actually takes
    class_subjects = Subject_data.objects.filter(class_name=student.class_name)
    # match student's Subject entries to Subject_data to compute correct total_max
    total_max = 0
    for stud_subj in student_subjects:
        sd = class_subjects.filter(subject_name=stud_subj.subject).first()
        if sd:
            total_max += sd.max_marks
    
    for subj in student_subjects:
        subject_name = subj.subject
        obtained = 0
        is_absent = False
        has_result = False

        # Query Result using the Subject object directly (not Subject_data)
        result = Result.objects.filter(
            exam_id=exam,
            student_id=student,
            subject_id=subj  # Use Subject object, not Subject_data
        ).first()

        if result:
            has_result = True
            if result.attendance_status == 'a':
                obtained = 0
                is_absent = True
            else:
                obtained = result.marks

        # find subject max marks from Subject_data
        subj_data = class_subjects.filter(subject_name=subject_name).first()
        max_marks = subj_data.max_marks if subj_data else 100

        result_data.append({
            'subject': subject_name,
            'total_marks': max_marks,
            'obtained_marks': obtained,
            'is_absent': is_absent,
            'has_result': has_result,
        })

        total_obtained += obtained

    percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0

    # Determine pass/fail and division for this student
    any_fail_mark = any((r['obtained_marks'] < 33) and not r['is_absent'] for r in result_data)
    any_absent = any(r['is_absent'] for r in result_data)
    missing_subjects = any(not r['has_result'] for r in result_data)

    passed = not (missing_subjects or any_absent or any_fail_mark)

    if not passed:
        division = 'Fail'
    else:
        if percentage >= 75:
            division = 'Distinction'
        elif percentage >= 60:
            division = 'First Division'
        elif percentage >= 45:
            division = 'Second Division'
        elif percentage >= 33:
            division = 'Pass'
        else:
            division = 'Fail'

    # Compute ranking among students of the same class who have admit cards for this exam
    rank = None
    classmates_cards = AdmitCard.objects.filter(exam_id=exam, student_id__class_name=student.class_name).select_related('student_id')
    rankings = []
    for card in classmates_cards:
        s = card.student_id
        s_subjects = Subject.objects.filter(student_id_id=s.pk)
        # use Subject_data max_marks for the student's class to compute total max (keeps percentage calculation consistent)
        s_class_subjects = Subject_data.objects.filter(class_name=s.class_name)
        s_total_max = sum([sd.max_marks for sd in s_class_subjects]) if s_class_subjects.exists() else 0
        s_total_obtained = 0
        s_missing = False
        s_any_absent = False
        s_any_fail = False
        for subj in s_subjects:
            res = Result.objects.filter(exam_id=exam, student_id=s, subject_id=subj).first()
            if not res:
                s_missing = True
                continue
            if res.attendance_status == 'a':
                s_any_absent = True
                obtained = 0
            else:
                obtained = res.marks or 0
            if obtained < 33:
                s_any_fail = True
            s_total_obtained += obtained
        s_percentage = round((s_total_obtained / s_total_max * 100), 2) if s_total_max > 0 else 0
        rankings.append({'student': s, 'percentage': s_percentage, 'total_obtained': s_total_obtained, 'passed': not (s_missing or s_any_absent or s_any_fail)})

    # sort and assign competition-style ranks
    if rankings:
        rankings_sorted = sorted(rankings, key=lambda x: x['percentage'], reverse=True)
        prev = None
        r = 0
        for idx, item in enumerate(rankings_sorted, start=1):
            if prev is None or item['percentage'] != prev:
                r = idx
            item['rank'] = r
            prev = item['percentage']
            if item['student'].pk == student.pk:
                rank = item['rank']

    # Consistency check: recompute percentage from marks and compare with displayed percentage
    tolerance = 0.1  # percent points
    expected_percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0
    error = expected_percentage - percentage
    is_inconsistent = abs(error) > tolerance

    context = {
        'student': student,
        'exam': exam,
        'results': result_data,
        'total_obtained': total_obtained,
        'total_max': total_max,
        'percentage': percentage,
        'expected_percentage': expected_percentage,
        'error': error,
        'is_inconsistent': is_inconsistent,
        'passed': passed,
        'division': division,
        'rank': rank,
    }

    return render(request, 'exams/student_result_report.html', context)

@staff_member_required
def result_list(request):
    # Show only students who have an admit card (released) for the latest exam
    latest_exam = Exam.objects.order_by('-date').first()

    student_data = []
    if latest_exam:
        admit_cards = AdmitCard.objects.filter(exam_id=latest_exam).select_related('student_id').order_by('student_id__class_name', 'student_id__name')
        for card in admit_cards:
            student = card.student_id
            # Calculate results summary for the student
            subjects_qs = Subject_data.objects.filter(class_name=student.class_name).order_by('subject_name')
            total_max = sum([s.max_marks for s in subjects_qs]) if subjects_qs.exists() else 0

            results_qs = Result.objects.filter(exam_id=latest_exam, student_id=student).select_related('subject_id')
            total_obtained = 0
            missing_subjects = False
            any_absent = False
            any_fail_mark = False

            if not subjects_qs.exists():
                missing_subjects = True

            # Sum marks, detect absents and failing marks (<33)
            for subj in subjects_qs:
                # Result.subject_id points to Student.Subject.subject (field name 'subject')
                res = results_qs.filter(subject_id__subject=subj.subject_name).first()
                if not res:
                    missing_subjects = True
                    continue
                if res.attendance_status == 'a':
                    any_absent = True
                    obtained = 0
                else:
                    obtained = res.marks or 0
                if obtained < 33:
                    any_fail_mark = True
                total_obtained += obtained

            percentage = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0

            # Determine pass/fail: fail if missing subjects, any absent, or any subject mark < 33
            passed = not (missing_subjects or any_absent or any_fail_mark)

            # Division mapping
            if not passed:
                division = 'Fail'
            else:
                if percentage >= 75:
                    division = 'Distinction'
                elif percentage >= 60:
                    division = 'First Division'
                elif percentage >= 45:
                    division = 'Second Division'
                elif percentage >= 33:
                    division = 'Pass'
                else:
                    division = 'Fail'

            first_subj = subjects_qs.first()
            first_subject_id = first_subj.pk if first_subj else ''

            student_data.append({
                'student': student,
                'has_results': results_qs.exists(),
                'first_subject_id': first_subject_id,
                'total_obtained': total_obtained,
                'total_max': total_max,
                'percentage': percentage,
                'passed': passed,
                'division': division,
            })
    else:
        # no exams yet; keep empty list
        student_data = []

    # Compute ranking (standard competition ranking; ties share the same rank)
    if student_data:
        student_data_sorted = sorted(student_data, key=lambda x: x.get('percentage', 0), reverse=True)
        prev_percent = None
        rank = 0
        for idx, s in enumerate(student_data_sorted, start=1):
            if prev_percent is None or s.get('percentage') != prev_percent:
                rank = idx
            s['rank'] = rank
            prev_percent = s.get('percentage')
    else:
        student_data_sorted = []

    context = {
        'students': student_data_sorted,
        'latest_exam': latest_exam,
    }
    return render(request, 'exams/result_list.html', context)

@staff_member_required
def result_detail(request, pk):
    result = get_object_or_404(Result, pk=pk)
    context = {
        'result': result,
    }
    return render(request, 'exams/result_detail.html', context)

@staff_member_required
def generate_admit_cards(request):
    exams = Exam.objects.all().order_by('-date')
    classes = Subject_data.objects.values_list('class_name', flat=True).distinct().order_by('class_name')

    if request.method == 'POST':
        exam_id = request.POST.get('exam')
        class_name = request.POST.get('class_name')

        if not exam_id:
            messages.error(request, "Please select an exam.")
        else:
            exam = get_object_or_404(Exam, pk=exam_id)

            if class_name:
                students = Student.objects.filter(class_name=class_name).order_by('name')
            else:
                students = Student.objects.all().order_by('name')

            created_count = 0
            for student in students:
                obj, created = AdmitCard.objects.get_or_create(
                    exam_id=exam,
                    student_id=student
                )
                if created:
                    created_count += 1

            if class_name:
                messages.success(request, f"Successfully generated {created_count} admit cards for {class_name} in {exam.name}.")
            else:
                messages.success(request, f"Successfully generated {created_count} admit cards for all students in {exam.name}.")

            return redirect('exams:generate_admit_cards')

    context = {
        'exams': exams,
        'classes': classes,
    }
    return render(request, 'exams/generate_admit_cards.html', context)

	
def view_admit_card(request, student_id, exam_id):
    student = get_object_or_404(Student, pk=student_id)
    exam = get_object_or_404(Exam, pk=exam_id)
    admit_card = get_object_or_404(AdmitCard, exam_id=exam, student_id=student)

    student_info = StudentInfo.objects.filter(student_id=student).first()
    parent_info = ParentInfo.objects.filter(student_id=student).first()

    print("="*70)
    print(f"[DEBUG] Admit Card View")
    print(f"[DEBUG] Student: {student.name}, ID: {student.student_id}, Roll: {getattr(student, 'roll_number', 'N/A')}, "
          f"Contact: {getattr(parent_info, 'parent_phone', 'N/A')}, Class: {student.class_name}, Exam: {exam.name}")

    subjects = Subject_data.objects.filter(class_name=student.class_name).order_by('subject_name')
    class_schedules = {}
    for subj in subjects:
        schedule = SubjectSchedule.objects.filter(exam=exam, subject=subj).first()
        if schedule:
            class_schedules.setdefault(subj.class_name, []).append({
                'subject_name': subj.subject_name,
                'exam_date': schedule.exam_date,
                'start_time': schedule.start_time,
                'end_time': schedule.end_time,
                'room': schedule.room,
            })
        else:
            print(f"[DEBUG] No schedule found for subject {subj.subject_name}")

    context = {
        'student': student,
        'exam': exam,
        'admit_card': admit_card,
        'student_info': student_info,
        'parent_info': parent_info,
        'class_schedules': class_schedules,
    }
    return render(request, 'exams/view_admit_card.html', context)

@staff_member_required
def choose_class_for_schedule(request):
    classes = Subject_data.objects.values_list('class_name', flat=True).distinct().order_by('class_name')
    exams = Exam.objects.order_by('-date')
    return render(request, 'exams/choose_class.html', {'classes': classes, 'exams': exams})
    

@staff_member_required
def add_subject_schedule(request, class_name):
    # Allow selecting an exam via GET param (exam=<id>), otherwise use latest
    exam_param = request.GET.get('exam') or request.POST.get('exam')
    if exam_param:
        try:
            latest_exam = Exam.objects.get(pk=int(exam_param))
        except (Exam.DoesNotExist, ValueError):
            latest_exam = Exam.objects.order_by('-date').first()
    else:
        latest_exam = Exam.objects.order_by('-date').first()
    subjects = Subject_data.objects.filter(class_name=class_name).order_by('subject_name')
    form = BulkSubjectScheduleForm(subjects, request.POST or None)

    if request.method == 'POST' and latest_exam and form.is_valid():
        created_count = 0
        for subj in subjects:
            exam_date = form.cleaned_data.get(f'date_{subj.pk}')
            start_time = form.cleaned_data.get(f'start_{subj.pk}')
            end_time = form.cleaned_data.get(f'end_{subj.pk}')
            room = form.cleaned_data.get(f'room_{subj.pk}')

            print(f"[DEBUG] Saving schedule for {subj.subject_name} (id={subj.pk}) exam={latest_exam.pk}")

            if exam_date and start_time and end_time:
                obj, created = SubjectSchedule.objects.update_or_create(
                    exam=latest_exam,
                    subject=subj,  # FIXED: Subject_data relation
                    defaults={
                        'exam_date': exam_date,
                        'start_time': start_time,
                        'end_time': end_time,
                        'room': room,
                    }
                )
                if created:
                    print(f"[DEBUG] Created new schedule for {subj.subject_name}")
                    created_count += 1
                else:
                    print(f"[DEBUG] Updated schedule for {subj.subject_name}")

        messages.success(request, f"Schedules saved for {class_name} in exam {latest_exam.name}.")
        return redirect('exams:choose_class_for_schedule')

    return render(request, 'exams/add_schedule_for_class.html', {
        'latest_exam': latest_exam,
        'class_name': class_name,
        'subjects': subjects,
        'form': form,
    })
@staff_member_required
def choose_class_for_view_admit_card(request):
    students = Student.objects.all().order_by('name')
    admit_cards = AdmitCard.objects.select_related('exam_id', 'student_id').order_by('student_id__name')

    if not admit_cards.exists():
        messages.warning(request, "No admit cards have been generated yet.")

    context = {
        'class_n': Choice.class_choice,
        'students': students,
        'admit_cards': admit_cards,
    }
    return render(request, 'exams/choose_class_view_admit_card.html', context)


@staff_member_required
def choose_exam_subject_for_marks(request):
    """View to choose exam, subject, and class for adding marks to multiple students"""
    exams = ExamModel.objects.all().order_by('-date')
    subjects = Subject_data.objects.all().order_by('subject_name').distinct()
    classes = Subject_data.objects.values_list('class_name', flat=True).distinct().order_by('class_name')
    
    if request.method == 'POST':
        exam_id = request.POST.get('exam')
        subject_id = request.POST.get('subject')
        class_name = request.POST.get('class_name')
        
        if not exam_id or not subject_id or not class_name:
            messages.error(request, "Please select exam, subject, and class.")
            return redirect('exams:choose_exam_subject_for_marks')
        
        return redirect('exams:add_marks_for_related_students', 
                       exam_id=exam_id, subject_id=subject_id, class_name=class_name)
    
    context = {
        'exams': exams,
        'subjects': subjects,
        'classes': classes,
        'class_choices': Choice.class_choice,
    }
    return render(request, 'exams/choose_exam_subject_for_marks.html', context)


@staff_member_required
def add_marks_for_related_students(request, exam_id, subject_id, class_name):
    """
    View function to add marks for multiple students in a class 
    for a specific exam and subject
    
    Args:
        exam_id: The ID of the exam
        subject_id: The ID of the subject
        class_name: The class name (e.g., '9', '10')
    """
    exam = get_object_or_404(ExamModel, pk=exam_id)
    subject = get_object_or_404(Subject_data, pk=subject_id)
    
    # Verify that the subject belongs to this class
    if subject.class_name != class_name:
        messages.error(request, "Invalid subject for the selected class.")
        return redirect('exams:choose_exam_subject_for_marks')
    
    # Get all students in the selected class
    students = Student.objects.filter(class_name=class_name).order_by('name')
    
    if not students.exists():
        messages.warning(request, f"No students found in class {class_name}.")
        return redirect('exams:choose_exam_subject_for_marks')
    
    form = StudentMarksForm(students, request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        created_count = 0
        updated_count = 0
        
        for student in students:
            marks_val = form.cleaned_data.get(f'marks_{student.pk}')
            attendance_val = form.cleaned_data.get(f'attendance_{student.pk}')
            
            if marks_val is not None:
                result, created = Result.objects.update_or_create(
                    exam_id=exam,
                    student_id=student,
                    subject_id=subject,
                    defaults={
                        'marks': marks_val,
                        'attendance_status': attendance_val,
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    updated_count += 1
        
        message = f"Marks saved successfully! Created: {created_count}, Updated: {updated_count}"
        messages.success(request, message)
        return redirect('exams:choose_exam_subject_for_marks')
    
    context = {
        'exam': exam,
        'subject': subject,
        'class_name': class_name,
        'students': students,
        'form': form,
    }
    return render(request, 'exams/add_marks_for_related_students.html', context)

@staff_member_required
def student_marks_entry(request):
    """
    View to select a student by class and proceed to marking their subjects.
    Allows staff to enter marks for a specific student's subjects related to their admit card.
    """
    form = StudentSelectionForm(class_choices=Choice.class_choice)
    students = []
    selected_class = None
    selected_student = None
    
    if request.method == 'POST':
        form = StudentSelectionForm(request.POST, class_choices=Choice.class_choice)
        if form.is_valid():
            selected_class = form.cleaned_data['class_name']
            selected_student = form.cleaned_data['student']
            exam_id = form.cleaned_data['exam'].pk
            
            # Redirect to the marks entry page for this student
            return redirect('exams:add_marks_for_student', 
                          student_id=selected_student.pk, 
                          exam_id=exam_id)
    
    context = {
        'form': form,
        'students': students,
    }
    return render(request, 'exams/student_marks_entry.html', context)


@staff_member_required
def get_students_by_class(request):
    """
    AJAX endpoint to fetch students for a selected class.
    Returns JSON list of students in the selected class.
    """
    class_name = request.GET.get('class_name')
    
    if not class_name:
        return JsonResponse({'students': []})
    
    students = Student.objects.filter(class_name=class_name).order_by('name').values('student_id', 'name')
    student_list = [{'id': s['student_id'], 'name': s['name']} for s in students]
    
    return JsonResponse({'students': student_list})


@staff_member_required
def add_marks_for_student(request, student_id, exam_id):
    """
    View to add marks for a specific student's subjects.
    Shows only the subjects related to the student's admit card.
    
    Args:
        student_id: ID of the student
        exam_id: ID of the exam
    """
    student = get_object_or_404(Student, pk=student_id)
    exam = get_object_or_404(ExamModel, pk=exam_id)
    
    # Get all subjects for this student (from Student.Subject relationship)
    subjects = Subject.objects.filter(student_id=student).order_by('subject')
    
    # Verify admit card exists for this student and exam
    admit_card = AdmitCard.objects.filter(exam_id=exam, student_id=student).first()
    if not admit_card:
        messages.warning(request, f"No admit card found for {student.name} in {exam.name}.")
        return redirect('exams:student_marks_entry')
    
    # Create form with student's subjects
    form = SingleStudentMarksForm(subjects, request.POST or None)
    
    if request.method == 'POST' and form.is_valid():
        exam_selected = form.cleaned_data['exam']
        created_count = 0
        updated_count = 0
        
        # Process marks for each subject
        for subject in subjects:
            marks_key = f'marks_{subject.pk}'
            attendance_key = f'attendance_{subject.pk}'
            
            if marks_key in form.cleaned_data and attendance_key in form.cleaned_data:
                marks_val = form.cleaned_data[marks_key]
                attendance_val = form.cleaned_data[attendance_key]
                
                result, created = Result.objects.update_or_create(
                    exam_id=exam_selected,
                    student_id=student,
                    subject_id=subject,
                    defaults={
                        'marks': marks_val,
                        'attendance_status': attendance_val,
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    updated_count += 1
        
        message = f"Marks recorded successfully for {student.name}! Created: {created_count}, Updated: {updated_count}"
        messages.success(request, message)
        # If this is an AJAX request return JSON so the page can show success and redirect via JS
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.accepts('application/json'):
            from django.urls import reverse
            return JsonResponse({'status': 'success', 'message': message, 'redirect': reverse('exams:student_marks_entry')})

        return redirect('exams:student_result_report', student_id=student.pk, exam_id=exam_selected.pk)
    
    # Get student info and existing marks
    student_info = StudentInfo.objects.filter(student_id=student).first()
    existing_marks = {}
    
    for subject in subjects:
        result = Result.objects.filter(
            exam_id=exam,
            student_id=student,
            subject_id=subject
        ).first()
        
        if result:
            existing_marks[subject.pk] = {
                'marks': result.marks,
                'attendance': result.attendance_status,
            }
    
    context = {
        'student': student,
        'exam': exam,
        'student_info': student_info,
        'subjects': subjects,
        'form': form,
        'existing_marks': existing_marks,
    }
    return render(request, 'exams/add_marks_for_student.html', context)


@staff_member_required
@require_POST
def delete_student_results(request, student_id, exam_id):
    """AJAX endpoint to delete all Result rows for a student in an exam."""
    student = get_object_or_404(Student, pk=student_id)
    exam = get_object_or_404(ExamModel, pk=exam_id)

    results_qs = Result.objects.filter(exam_id=exam, student_id=student)
    deleted_count = results_qs.count()
    results_qs.delete()

    return JsonResponse({'deleted': deleted_count})
