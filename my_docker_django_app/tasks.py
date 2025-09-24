from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task
def add_numbers(x, y):
    """
    Simple task example for testing Celery
    """
    result = x + y
    logger.info(f"Adding {x} + {y} = {result}")
    return result

@shared_task
def send_notification_email(subject, message, recipient_email):
    """
    Send notification email
    """
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email='noreply@yourdomain.com',
            recipient_list=[recipient_email],
            fail_silently=False,
        )
        logger.info(f"Email sent to {recipient_email}")
        return f"Email sent successfully to {recipient_email}"
    except Exception as e:
        logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
        raise

@shared_task
def cleanup_old_data():
    """
    Example periodic task - clean up old data
    This would be scheduled using Celery Beat
    """
    from django.contrib.auth.models import User
    from datetime import timedelta
    
    # Example: Log active users count
    active_users = User.objects.filter(last_login__gte=timezone.now() - timedelta(days=30))
    logger.info(f"Cleanup task running. Active users in last 30 days: {active_users.count()}")
    
    # Add your cleanup logic here
    # For example: delete old log entries, clean temp files, etc.
    
    return f"Cleanup completed at {timezone.now()}"

@shared_task
def generate_daily_report():
    """
    Example scheduled task - generate daily reports
    """
    from django.contrib.auth.models import User
    
    total_users = User.objects.count()
    recent_users = User.objects.filter(date_joined__gte=timezone.now() - timedelta(days=1)).count()
    
    report_data = {
        'date': timezone.now().strftime('%Y-%m-%d'),
        'total_users': total_users,
        'new_users_today': recent_users,
    }
    
    logger.info(f"Daily report generated: {report_data}")
    
    # You could save this to a file, send via email, etc.
    return report_data