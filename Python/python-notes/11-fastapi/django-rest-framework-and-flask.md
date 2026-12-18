# Django REST Framework and Flask for a mobile backend

FastAPI uses type declarations and Pydantic to validate contracts. Django provides models, migrations, auth and admin, and Django REST Framework (DRF) adds API serializers, views and permissions. Flask offers routing and request handling with extensions selected by the team. [DRF quickstart](https://www.django-rest-framework.org/tutorial/quickstart/) · [Flask documentation](https://flask.palletsprojects.com/)

**हिंदी में।** FastAPI typed APIs और async I/O के लिए सुविधाजनक है। Django + DRF में ORM, migrations, authentication और serializers मिलते हैं। Flask छोटा framework है जिसमें extensions खुद चुन सकते हैं।

## DRF example

In a configured Django app using PostgreSQL, add a model and owner-scoped API. Register the router in the project's URL configuration. Configure the application's authentication backend as required by its clients.

```python
# models.py
from django.conf import settings
from django.db import models

class Task(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    completed = models.BooleanField(default=False)
```

```python
# serializers.py
from rest_framework import serializers
from .models import Task

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ("id", "title", "completed")
        read_only_fields = ("id",)
```

```python
# views.py
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from .models import Task
from .serializers import TaskSerializer

class TaskViewSet(ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user).order_by("id")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
```

```python
# urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet

router = DefaultRouter()
router.register("tasks", TaskViewSet, basename="task")
urlpatterns = [path("api/", include(router.urls))]
```

Use `python manage.py makemigrations` and `python manage.py migrate` against the intended environment. Configure pagination for list endpoints and write APIClient tests for authenticated access, validation and a second user's attempt to retrieve or modify the task.

## Flask example

The following small illustration uses dependency injection through an app factory. A production repository must apply the supplied caller ID to its query.

```python
from flask import Flask, jsonify, request

def create_app(repo, authenticate):
    app = Flask(__name__)

    @app.get("/api/tasks")
    def tasks():
        caller = authenticate(request.headers.get("Authorization"))
        if caller is None:
            return jsonify(error="authentication_required"), 401
        return jsonify(repo.list_for_owner(caller))

    return app
```

In Flask, configure database/session lifetime, schema validation, error mapping and a WSGI deployment server. A long-lived streaming or agent service may fit an ASGI-based framework better. Check the actual request lifecycle and workload.

## Interview questions

**Q. What is DRF's ModelSerializer?**

**A.** It defines serialization and validation using a Django model, with explicit allowed fields and customization for cross-field validation. Keep owner assignment in trusted server code.

**Q. Authentication versus permission?**

**A.** Authentication establishes identity. Permissions determine whether that identity can perform an operation. Filter object queries by the caller, and test both list and detail behavior.

**Q. Django migrations versus Alembic?**

**A.** Django generates model migration operations through its migration system. Alembic manages SQLAlchemy schema changes. Review generated migration scripts, plan data backfills and test compatibility before rollout.

**Q. How do you diagnose an N+1 query in Django?**

**A.** Count SQL queries for a representative list endpoint, then apply `select_related` to appropriate single-valued relationships or `prefetch_related` to collections. Compare query count, result correctness and memory cost.

**Q. When should you choose Flask, Django or FastAPI?**

**A.** Consider the existing codebase, expected request workload, admin/ORM needs, async integrations, and team expertise. Verify performance using representative traffic and database queries.

**Q. How can you test the same mobile API against all three frameworks?**

**A.** Define the HTTP contract (status, payload, auth and pagination), then exercise equivalent fixtures with each framework's client and a shared set of contract assertions.
