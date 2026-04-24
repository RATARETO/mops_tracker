from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User

from .models import Project, Task, Comment
from .serializers import ProjectSerializer, TaskSerializer, CommentSerializer
from .permissions import IsProjectParticipant, TaskPermission, CommentPermission
from .filters import TaskFilter, CommentFilter

from django_filters.rest_framework import DjangoFilterBackend
filter_backends = [DjangoFilterBackend]


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, IsProjectParticipant]

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(owner=user) | Project.objects.filter(
            participants=user
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, TaskPermission]
    filter_backends = [__import__("django_filters.rest_framework").rest_framework.DjangoFilterBackend]
    filterset_class = TaskFilter

    def get_queryset(self):
        user = self.request.user
        user_projects = Project.objects.filter(owner=user) | Project.objects.filter(
            participants=user
        )
        return Task.objects.filter(project__in=user_projects)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, CommentPermission]
    filter_backends = [__import__("django_filters.rest_framework").rest_framework.DjangoFilterBackend]
    filterset_class = CommentFilter

    def get_queryset(self):
        user = self.request.user
        user_projects = Project.objects.filter(owner=user) | Project.objects.filter(
            participants=user
        )
        return Comment.objects.filter(task__project__in=user_projects)

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """Простая регистрация пользователя для сотрудников."""
    username = request.data.get("username")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"error": "username и password обязательны"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Пользователь с таким именем уже существует"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    User.objects.create_user(username=username, password=password)
    return Response({"message": "Пользователь успешно создан"}, status=status.HTTP_201_CREATED)