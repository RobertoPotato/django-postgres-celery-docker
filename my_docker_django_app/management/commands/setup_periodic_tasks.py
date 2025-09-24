from django.core.management.base import BaseCommand
from django_celery_beat.models import PeriodicTask, IntervalSchedule, CrontabSchedule
import json

class Command(BaseCommand):
    help = 'Setup periodic tasks for Celery Beat'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Setting up periodic tasks...'))

        # Create schedules
        # Every 30 seconds
        interval_30s, created = IntervalSchedule.objects.get_or_create(
            every=30,
            period=IntervalSchedule.SECONDS,
        )
        
        # Every 5 minutes
        interval_5m, created = IntervalSchedule.objects.get_or_create(
            every=5,
            period=IntervalSchedule.MINUTES,
        )

        # Daily at 2:00 AM
        daily_schedule, created = CrontabSchedule.objects.get_or_create(
            minute=0,
            hour=2,
            day_of_week='*',
            day_of_month='*',
            month_of_year='*',
        )

        # Create periodic tasks
        
        # Test task every 30 seconds (for demonstration)
        PeriodicTask.objects.get_or_create(
            name='Test Addition Task',
            defaults={
                'task': 'my_docker_django_app.tasks.add_numbers',
                'interval': interval_30s,
                'args': json.dumps([10, 20]),
                'enabled': True,
            }
        )

        # Cleanup task every 5 minutes
        PeriodicTask.objects.get_or_create(
            name='Cleanup Old Data',
            defaults={
                'task': 'my_docker_django_app.tasks.cleanup_old_data',
                'interval': interval_5m,
                'enabled': True,
            }
        )

        # Daily report at 2:00 AM
        PeriodicTask.objects.get_or_create(
            name='Generate Daily Report',
            defaults={
                'task': 'my_docker_django_app.tasks.generate_daily_report',
                'crontab': daily_schedule,
                'enabled': True,
            }
        )

        self.stdout.write(
            self.style.SUCCESS('Successfully created periodic tasks!')
        )
        
        # Display created tasks
        tasks = PeriodicTask.objects.all()
        self.stdout.write(f'\nCurrent periodic tasks:')
        for task in tasks:
            status = "✅ Enabled" if task.enabled else "❌ Disabled"
            if task.interval:
                schedule = f"Every {task.interval}"
            elif task.crontab:
                schedule = f"Cron: {task.crontab}"
            else:
                schedule = "No schedule"
            
            self.stdout.write(f"  • {task.name} - {schedule} - {status}")