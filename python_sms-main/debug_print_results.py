from exams.models import AdmitCard, Result
from student.models import Subject_data, Subject, Student
from admin_.models import Exam

latest = Exam.objects.order_by('-date').first()
print('Latest exam:', latest)
if not latest:
    print('No latest exam')
else:
    cards = AdmitCard.objects.filter(exam_id=latest).select_related('student_id')
    print('Admit cards:', cards.count())
    for card in cards:
        s = card.student_id
        subjects = Subject_data.objects.filter(class_name=s.class_name)
        total_max = subjects.count() * 100 if subjects.count() else 0
        total_obtained = 0
        missing = False
        any_absent = False
        any_fail = False
        for subj in subjects:
            # look up Result by matching subject name to student's Subject.subject
            res = Result.objects.filter(exam_id=latest, student_id=s, subject_id__subject=subj.subject_name).first()
            if not res:
                missing = True
                continue
            if res.attendance_status == 'a':
                any_absent = True
                obtained = 0
            else:
                obtained = res.marks or 0
            if obtained < 33:
                any_fail = True
            total_obtained += obtained
        perc = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0
        print(s.name, 'class', s.class_name, 'total', total_obtained, '/', total_max, 'perc', perc, 'missing', missing, 'absent', any_absent, 'fail', any_fail)
print('Done')
