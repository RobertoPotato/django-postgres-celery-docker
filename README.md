# 🐳 Django + PostgreSQL + Celery + Beat Docker Setup

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)](https://python.org/)
[![Django](https://img.shields.io/badge/Django-5.2.6-green?logo=django&logoColor=white)](https://djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue?logo=postgresql&logoColor=white)](https://postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-red?logo=redis&logoColor=white)](https://redis.io/)
[![Celery](https://img.shields.io/badge/Celery-5.4.0-37b24d?logo=celery&logoColor=white)](https://celeryproject.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ed?logo=docker&logoColor=white)](https://docker.com/)

A complete Django application with Celery background tasks, periodic job scheduling, and database integration, all containerized with Docker Compose. This is the base django project with celery added and all dockerized

## 🚀 Features

- **🌐 Django Web Application** - Modern Python web framework with home page
- **🐘 PostgreSQL Database** - Robust relational database
- **📦 Redis Message Broker** - High-performance message queuing
- **🔄 Celery Workers** - Asynchronous task processing
- **⏰ Celery Beat Scheduler** - Database-backed periodic tasks
- **🎛️ Django Admin Integration** - Manage tasks through web interface
- **🐳 Docker Containerization** - Easy deployment and scaling
- **📊 Task Result Storage** - Track execution history
- **📁 Media File Management** - External Docker volumes for file uploads
- **🎨 Static File Collection** - Automated during Docker build
- **🧪 Built-in Testing Interface** - Test uploads and tasks via web UI

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Architecture](#-architecture)
- [Services](#-services)
- [Testing & Monitoring](#-testing--monitoring)
- [Development Commands](#-development-commands)
- [Docker Networking Explained](#-docker-networking-explained)
- [Production Deployment](#-production-deployment)
- [Troubleshooting](#-troubleshooting)

## ⚡ Quick Start

### Prerequisites
- 🐳 Docker & Docker Compose
- 🔧 Git

### 1️⃣ Clone & Start
```bash
git clone <your-repo>
cd my_docker_django_app

# Start all services
docker compose up -d
```

### 2️⃣ Initialize Database
```bash
# Run migrations
docker compose exec django-web python manage.py migrate

# Create admin user
docker compose exec django-web python manage.py shell -c "
from django.contrib.auth.models import User
User.objects.create_superuser('someuser', '', 'somepassword')
print('✅ Admin user created: someuser/somepassword')
"
```

### 3️⃣ Access Services
- 🌐 **Django App**: http://localhost:8000 (Home page with testing interface)
- 🎛️ **Admin Panel**: http://localhost:8000/admin (someuser/somepassword)
- 🔄 **Celery Status**: http://localhost:8000/celery/status/ (Task monitoring)
- 📁 **Media Files**: http://localhost:8000/media/ (Uploaded files)
- 🐘 **PostgreSQL**: localhost:4321
- 📦 **Redis**: localhost:6380

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Docker Network"
        A[Django Web<br/>:8000] --> B[PostgreSQL<br/>:5432]
        A --> C[Redis<br/>:6379]
        D[Celery Worker] --> B
        D --> C
        E[Celery Beat] --> B
        E --> C
        E --> D
    end
    
    subgraph "Host Machine"
        F[localhost:8000] --> A
        G[localhost:4321] --> B
        H[localhost:6380] --> C
    end
```

## 🛠️ Services

| Service | Container Name | Internal Port | External Port | Purpose |
|---------|---------------|---------------|---------------|---------|
| 🌐 Django | `django-docker` | 8000 | 8000 | Web application |
| 🐘 PostgreSQL | `my_docker_django_app-db-1` | 5432 | 4321 | Database |
| 📦 Redis | `my_docker_django_app-redis-1` | 6379 | 6380 | Message broker |
| 🔄 Celery Worker | `celery-worker` | - | - | Task processor |
| ⏰ Celery Beat | `celery-beat` | - | - | Task scheduler |

## 🧪 Testing & Monitoring

### 🌐 Web Interface Testing

Visit http://localhost:8000 for the built-in testing interface:

- **📁 File Upload Testing**: Test media file uploads with Docker volumes
- **🔄 Celery Task Testing**: Trigger background tasks and see results
- **📊 Task Monitoring**: View recent task results and periodic task status
- **🎛️ Admin Access**: Direct links to Django admin and Celery status

### 📁 Media File Management

```bash
# Test file upload via web interface or curl
curl -X POST -F "file=@test.txt" http://localhost:8000/test-upload/

# Check uploaded files in Docker volume
docker volume inspect my_docker_django_app_media_files

# Access uploaded files
# Files are available at: http://localhost:8000/media/filename.ext
```

### 🎨 Static Files

Static files are automatically collected during Docker build:

```bash
# Static files are built into the container
# Available at: http://localhost:8000/static/

# Manually collect static files (if needed)
docker compose exec django-web python manage.py collectstatic --noinput
```

### Check Service Status
```bash
# View all running containers
docker compose ps

# Check service logs
docker compose logs django-web
docker compose logs celery-worker
docker compose logs celery-beat
docker compose logs redis
docker compose logs db
```

### Test Database Connection
```bash
# Django database check
docker compose exec django-web python manage.py check --database default

# Test query
docker compose exec django-web python manage.py shell -c "
from django.contrib.auth.models import User
print(f'Users in database: {User.objects.count()}')
"
```

### Test Celery Tasks

#### 📋 Check Registered Tasks
```bash
docker compose exec celery-worker celery -A my_docker_django_app inspect registered
```

#### 🚀 Manual Task Execution
```bash
# Test addition task
docker compose exec django-web python manage.py shell -c "
from my_docker_django_app.tasks import add_numbers
result = add_numbers.delay(15, 25)
print(f'Task ID: {result.id}')
"

# Test cleanup task
docker compose exec django-web python manage.py shell -c "
from my_docker_django_app.tasks import cleanup_old_data
result = cleanup_old_data.delay()
print(f'Cleanup task queued: {result.id}')
"
```

#### ⏰ Check Periodic Tasks
```bash
docker compose exec django-web python manage.py shell -c "
from django_celery_beat.models import PeriodicTask
from django_celery_results.models import TaskResult

print('=== PERIODIC TASKS ===')
for task in PeriodicTask.objects.all():
    status = '✅ Enabled' if task.enabled else '❌ Disabled'
    print(f'{task.name}: {task.task} - {status}')

print('\n=== RECENT TASK RESULTS ===')
for result in TaskResult.objects.order_by('-date_created')[:5]:
    print(f'{result.task_name}: {result.status} - {result.date_created}')
"
```

### Monitor Task Execution
```bash
# Follow worker logs in real-time
docker compose logs -f celery-worker

# Follow beat scheduler logs
docker compose logs -f celery-beat

# Check Redis activity
docker compose exec redis redis-cli monitor
```

## 💻 Development Commands

### Container Management
```bash
# Stop all services
docker compose down

# Rebuild containers (includes collectstatic)
docker compose build --no-cache

# Restart specific service
docker compose restart django-web

# View container resource usage
docker stats
```

### 📁 Docker Volume Management
```bash
# List all volumes
docker volume ls

# Inspect media volume
docker volume inspect my_docker_django_app_media_files

# Backup media files
docker run --rm -v my_docker_django_app_media_files:/source -v $(pwd):/backup alpine tar czf /backup/media_backup.tar.gz -C /source .

# Restore media files
docker run --rm -v my_docker_django_app_media_files:/target -v $(pwd):/backup alpine tar xzf /backup/media_backup.tar.gz -C /target

# Clean up unused volumes (CAUTION: This removes data!)
docker volume prune
```

### Database Operations
```bash
# Create new migrations
docker compose exec django-web python manage.py makemigrations

# Apply migrations
docker compose exec django-web python manage.py migrate

# Database shell
docker compose exec django-web python manage.py dbshell

# Django shell
docker compose exec django-web python manage.py shell
```

### Task Management
```bash
# Create periodic tasks programmatically
docker compose exec django-web python manage.py shell -c "
from django_celery_beat.models import PeriodicTask, IntervalSchedule
import json

schedule, _ = IntervalSchedule.objects.get_or_create(
    every=60, period=IntervalSchedule.SECONDS
)

PeriodicTask.objects.get_or_create(
    name='Hourly Cleanup',
    defaults={
        'task': 'my_docker_django_app.tasks.cleanup_old_data',
        'interval': schedule,
        'enabled': True,
    }
)
print('✅ Task created!')
"
```

## 🌐 Docker Networking Explained

### 🔑 Key Concepts

#### Internal vs External Communication
```bash
# ❌ WRONG: Django trying to connect to external port
DATABASE_HOST=localhost
DATABASE_PORT=4321

# ✅ CORRECT: Django using internal service communication
DATABASE_HOST=db
DATABASE_PORT=5432
```

#### Service Name Resolution
```bash
# Inside Docker network, containers communicate using service names:
# django-web -> db:5432 (PostgreSQL)
# django-web -> redis:6379 (Redis)
# celery-worker -> db:5432 (Database)
# celery-worker -> redis:6379 (Message broker)
```

#### Port Mapping Format
```yaml
ports:
  - "HOST_PORT:CONTAINER_PORT"
  - "4321:5432"  # Host 4321 -> Container 5432
```

### 🐛 Common Networking Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `Connection refused` | Using external port internally | Use service name + internal port |
| `Port already in use` | Host port conflict | Change external port mapping |
| `Name resolution failed` | Wrong service name | Check `docker compose ps` for names |

### 🔍 Network Debugging
```bash
# Inspect Docker networks
docker network ls
docker network inspect my_docker_django_app_default

# Test connectivity between containers
docker compose exec django-web ping db
docker compose exec django-web ping redis

# Check port availability
sudo lsof -i :4321
sudo lsof -i :6380
```

## 🚀 Production Deployment

### 📋 Pre-deployment Checklist
- ✅ Static files are collected during Docker build
- ✅ Media files use persistent Docker volumes
- ✅ Celery worker and beat services included
- ✅ Database migrations ready
- ✅ Environment variables configured

### Environment Variables
```bash
# .env.production
DJANGO_SECRET_KEY=your-super-secret-production-key
DEBUG=False
DJANGO_ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_NAME=production_db
DATABASE_USERNAME=production_user
DATABASE_PASSWORD=secure-production-password
DATABASE_HOST=db
DATABASE_PORT=5432
CELERY_BROKER_URL=redis://redis:6379/0
```

### 🐳 Production Docker Compose

The `docker-compose.prod.yml` includes:
- **Nginx** reverse proxy with SSL support
- **Static file serving** via Nginx (collected during build)
- **Media file volumes** for persistent uploads
- **Celery worker** and **beat scheduler** services
- **Internal networking** for security
- **Health checks** and restart policies

```bash
# Deploy to production
docker compose -f docker-compose.prod.yml up -d

# Run initial setup
docker compose -f docker-compose.prod.yml exec django-web python manage.py migrate
docker compose -f docker-compose.prod.yml exec django-web python manage.py setup_periodic_tasks
```

### Production Docker Compose
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  django-web:
    image: your-registry.com/django-app:latest
    environment:
      DEBUG: "False"
      DJANGO_ALLOWED_HOSTS: ${PRODUCTION_DOMAIN}
    restart: unless-stopped
    
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    restart: unless-stopped
```

### Scaling Commands
```bash
# Scale workers
docker compose up -d --scale celery-worker=3

# Deploy new version
docker compose pull
docker compose up -d
docker compose exec django-web python manage.py migrate
```

## 🔧 Troubleshooting

### Common Issues & Solutions

#### 🐘 Database Connection Issues
```bash
# Check if PostgreSQL is running
docker compose logs db

# Test connection from Django
docker compose exec django-web python manage.py check --database default

# Reset database (⚠️ CAUTION: Data loss!)
docker compose down -v
docker compose up -d
docker compose exec django-web python manage.py migrate
```

#### 🔄 Celery Not Processing Tasks
```bash
# Check worker status
docker compose exec celery-worker celery -A my_docker_django_app inspect active

# Restart worker
docker compose restart celery-worker

# Check Redis connection
docker compose exec celery-worker python -c "
import redis
r = redis.Redis(host='redis', port=6379)
print(f'Redis ping: {r.ping()}')
"
```

#### ⏰ Celery Beat Not Scheduling
```bash
# Check beat logs
docker compose logs celery-beat

# Verify database tables exist
docker compose exec django-web python manage.py shell -c "
from django_celery_beat.models import PeriodicTask
print(f'Periodic tasks count: {PeriodicTask.objects.count()}')
"

# Restart beat scheduler
docker compose restart celery-beat
```

#### 🌐 Django Admin Issues
```bash
# Create/reset admin user
docker compose exec django-web python manage.py shell -c "
from django.contrib.auth.models import User
user, created = User.objects.get_or_create(username='admin')
user.set_password('password')
user.is_staff = True
user.is_superuser = True
user.save()
print('✅ Admin user ready')
"

# Collect static files (if needed)
docker compose exec django-web python manage.py collectstatic --noinput
```

### 🔍 Debug Mode
```bash
# Enable verbose logging
export DJANGO_LOGLEVEL=debug

# Run services in foreground
docker compose up  # (without -d)

# Check container health
docker compose exec django-web python manage.py check
```

## 🎯 Available Tasks

| Task Name | Description | Schedule |
|-----------|-------------|----------|
| `add_numbers` | Test task for adding numbers | Every 30 seconds |
| `cleanup_old_data` | Maintenance cleanup | Manual/Configurable |
| `generate_daily_report` | Generate reports | Daily at 2 AM |
| `send_notification_email` | Send emails | Manual |

## 📚 Useful Resources

- 📖 [Django Documentation](https://docs.djangoproject.com/)
- 🔄 [Celery Documentation](https://docs.celeryproject.org/)
- 🐳 [Docker Compose Reference](https://docs.docker.com/compose/)
- 🐘 [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- 📦 [Redis Documentation](https://redis.io/documentation)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

---

**🎉 Happy Coding!** If you found this setup helpful, please ⭐ star the repository!
