from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, Comment


class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username"]


class ProjectSerializer(serializers.ModelSerializer):
    owner = UserSimpleSerializer(read_only=True)
    participants = UserSimpleSerializer(many=True, read_only=True)
    participant_ids = serializers.ListField(
        child=serializers.IntegerField(), write_only=True, required=False
    )

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "owner",
            "participants",
            "participant_ids",
            "created_at",
        ]

    def create(self, validated_data):
        participant_ids = validated_data.pop("participant_ids", [])
        project = Project.objects.create(**validated_data)
        if participant_ids:
            project.participants.add(*participant_ids)
        return project

    def update(self, instance, validated_data):
        participant_ids = validated_data.pop("participant_ids", None)
        instance.name = validated_data.get("name", instance.name)
        instance.save()
        if participant_ids is not None:
            instance.participants.set(participant_ids)
        return instance


class TaskSerializer(serializers.ModelSerializer):
    author = UserSimpleSerializer(read_only=True)
    assignee = UserSimpleSerializer(read_only=True)
    assignee_id = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "priority",
            "status",
            "deadline",
            "author",
            "assignee",
            "assignee_id",
            "project",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["author", "created_at", "updated_at"]

    def validate(self, data):
        assignee_id = data.get("assignee_id")
        project = data.get("project") or getattr(self.instance, "project", None)

        if isinstance(project, int):
            project = Project.objects.get(pk=project)

        if assignee_id is not None:
            if not project.participants.filter(id=assignee_id).exists():
                raise serializers.ValidationError(
                    {"assignee_id": "Исполнитель должен быть участником проекта."}
                )
        return data

    def create(self, validated_data):
        assignee_id = validated_data.pop("assignee_id", None)
        task = Task.objects.create(**validated_data)
        if assignee_id:
            task.assignee = User.objects.get(id=assignee_id)
            task.save()
        return task

    def update(self, instance, validated_data):
        assignee_id = validated_data.pop("assignee_id", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if assignee_id is not None:
            instance.assignee = (
                User.objects.get(id=assignee_id) if assignee_id else None
            )
        instance.save()
        return instance


class CommentSerializer(serializers.ModelSerializer):
    author = UserSimpleSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "task", "author", "text", "created_at"]
        read_only_fields = ["author", "created_at"]