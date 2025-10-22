from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.conf import settings
import os
from .tasks import add_numbers, send_notification_email, cleanup_old_data
from django_celery_results.models import TaskResult
from django_celery_beat.models import PeriodicTask
import json

def home(request):
    """Home page with upload form"""
    return render(request, 'home.html')

@csrf_exempt
def test_media_upload(request):
    """Test endpoint for media file uploads"""
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        
        # Save file to media directory
        file_path = os.path.join(settings.MEDIA_ROOT, uploaded_file.name)
        with open(file_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        return JsonResponse({
            'success': True,
            'message': f'File {uploaded_file.name} uploaded successfully',
            'file_url': f'{settings.MEDIA_URL}{uploaded_file.name}',
            'file_size': uploaded_file.size
        })
    
    return JsonResponse({'error': 'No file uploaded'}, status=400)

def celery_status(request):
    """View to check Celery status and recent tasks"""
    
    # Recent task results
    recent_tasks = TaskResult.objects.order_by('-date_created')[:10]
    
    # Periodic tasks
    periodic_tasks = PeriodicTask.objects.all()
    
    context = {
        'recent_tasks': recent_tasks,
        'periodic_tasks': periodic_tasks,
    }
    
    if request.headers.get('Accept') == 'application/json':
        # Return JSON for API requests
        data = {
            'recent_tasks': [
                {
                    'id': task.task_id,
                    'name': task.task_name,
                    'status': task.status,
                    'result': task.result,
                    'date_created': task.date_created.isoformat(),
                }
                for task in recent_tasks
            ],
            'periodic_tasks': [
                {
                    'name': task.name,
                    'task': task.task,
                    'enabled': task.enabled,
                    'schedule': str(task.interval) if task.interval else str(task.crontab),
                }
                for task in periodic_tasks
            ]
        }
        return JsonResponse(data)
    
    # Return HTML template
    return render(request, 'celery_status.html', context)

@csrf_exempt
def trigger_task(request):
    """View to manually trigger tasks"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body) if request.body else {}
            task_type = data.get('task', 'add_numbers')
            
            if task_type == 'add_numbers':
                x = data.get('x', 10)
                y = data.get('y', 20)
                result = add_numbers.delay(x, y)
                
            elif task_type == 'cleanup':
                result = cleanup_old_data.delay()
                
            elif task_type == 'email':
                subject = data.get('subject', 'Test Email')
                message = data.get('message', 'This is a test email from Celery')
                email = data.get('email', 'test@example.com')
                result = send_notification_email.delay(subject, message, email)
                
            else:
                return JsonResponse({'error': 'Unknown task type'}, status=400)
            
            return JsonResponse({
                'success': True,
                'task_id': result.id,
                'task_type': task_type,
                'message': f'Task {task_type} queued successfully'
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Only POST method allowed'}, status=405)