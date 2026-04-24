import django_filters
from .models import Task, Comment


class TaskFilter(django_filters.FilterSet):
    project = django_filters.NumberFilter(field_name="project__id")
    status = django_filters.CharFilter(lookup_expr="iexact")
    priority = django_filters.CharFilter(lookup_expr="iexact")
    assignee = django_filters.NumberFilter(field_name="assignee__id")
    deadline = django_filters.DateFilter(lookup_expr="exact")

    class Meta:
        model = Task
        fields = ["project", "status", "priority", "assignee", "deadline"]


class CommentFilter(django_filters.FilterSet):
    task = django_filters.NumberFilter(field_name="task__id")

    class Meta:
        model = Comment
        fields = ["task"]