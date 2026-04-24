from rest_framework import permissions


class IsProjectParticipant(permissions.BasePermission):
    """Разрешает доступ, если пользователь владелец или участник проекта."""

    def has_object_permission(self, request, view, obj):
        return request.user.is_authenticated and (
            request.user == obj.owner
            or obj.participants.filter(id=request.user.id).exists()
        )


class TaskPermission(permissions.BasePermission):
    """Гибкие права для задач согласно ТЗ."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        project = obj.project
        is_owner = user == project.owner
        is_participant = project.participants.filter(id=user.id).exists()
        is_assignee = obj.assignee == user
        is_author = obj.author == user

        if not (is_owner or is_participant):
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if is_owner:
            return True

        if request.method in ("PUT", "PATCH"):
            if is_assignee:
                allowed = {"status", "priority"}
                return set(request.data.keys()).issubset(allowed)
            if is_author and not is_owner:
                return set(request.data.keys()) == {"description"}

        if request.method == "DELETE":
            return is_author or is_owner

        return False


class CommentPermission(permissions.BasePermission):
    """Комментарии могут видеть участники проекта. Изменять/удалять — только автор или владелец."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        project = obj.task.project
        is_owner = user == project.owner
        is_participant = project.participants.filter(id=user.id).exists()

        if not (is_owner or is_participant):
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if request.method == "DELETE":
            return obj.author == user or is_owner

        return obj.author == user