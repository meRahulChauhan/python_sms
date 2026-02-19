# student/management/commands/load_subjects.py
from django.core.management.base import BaseCommand
from home.models import Choice
from student.models import Subject_data  # ← Use your model name

class Command(BaseCommand):
    help = 'Load subjects from Choice.subject_list into subject_data table'

    def handle(self, *args, **options):
        added = 0
        for class_key, data in Choice.subject_list.items():
            for subj_type in ['base', 'elective', 'optional']:
                for name in data.get(subj_type, []):
                    obj, created = Subject_data.objects.get_or_create(
                        class_name=class_key,
                        subject_name=name,
                        subject_type=subj_type,
                        defaults={'max_marks': 100}
                    )
                    if created:
                        added += 1
                        self.stdout.write(f"Added: {name} ({class_key} - {subj_type})")

        self.stdout.write(self.style.SUCCESS(f'Successfully added {added} new subjects to subject_data table'))
