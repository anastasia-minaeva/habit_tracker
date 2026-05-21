from rest_framework import serializers
from django.contrib.auth import get_user_model
from datetime import date

from .models import Habit, HabitRecord

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, min_length=8, style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "is_staff", "is_active", "date_joined")
        read_only_fields = ("date_joined",)


class HabitSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = Habit
        fields = (
            "id",
            "owner",
            "title",
            "description",
            "frequency",
            "status",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "owner")

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                # Название привычки должно содержать не менее 3 символов
            )
        return value


class HabitRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitRecord
        fields = ("id", "habit", "date", "comment", "created_at")
        read_only_fields = ("id", "created_at", "habit")

    def validate_date(self, value):
        if value > date.today():
            raise serializers.ValidationError(
                "Нельзя отмечать выполнение для будущей даты."
            )
        return value


class StatsSerializer(serializers.Serializer):
    habit_id = serializers.IntegerField(read_only=True)
    habit_title = serializers.CharField(read_only=True)
    frequency = serializers.CharField(read_only=True)
    total_records = serializers.IntegerField(read_only=True)
    success_rate = serializers.FloatField(read_only=True)
    current_streak = serializers.IntegerField(read_only=True)
    max_streak = serializers.IntegerField(read_only=True)
    period_days = serializers.IntegerField(read_only=True)
