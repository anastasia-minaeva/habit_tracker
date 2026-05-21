from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    # Расширенная модель пользователя с уникальным email
    email = models.EmailField(unique=True, verbose_name="Email")
    bio = models.TextField(blank=True, verbose_name="О себе")

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        db_table = "users_customuser"

    def __str__(self):
        return self.username


class Habit(models.Model):
    # Модель привычки пользователя
    class Frequency(models.TextChoices):
        DAILY = "daily", "Ежедневно"
        WEEKLY = "weekly", "Еженедельно"

    class Status(models.TextChoices):
        ACTIVE = "active", "Активна"
        ARCHIVED = "archived", "Архивирована"

    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Владелец",
    )
    title = models.CharField(max_length=255, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    frequency = models.CharField(
        max_length=10,
        choices=Frequency.choices,
        default=Frequency.DAILY,
        verbose_name="Периодичность",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]
        db_table = "habits_habit"

    def __str__(self):
        return f"{self.title} ({self.user.username})"


class HabitRecord(models.Model):
    # Модель фиксации факта выполнения привычки

    habit = models.ForeignKey(
        Habit, on_delete=models.CASCADE, related_name="records", verbose_name="Привычка"
    )
    date = models.DateField(verbose_name="Дата выполнения")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата записи")

    class Meta:
        verbose_name = "Запись выполнения"
        verbose_name_plural = "Записи выполнения"
        unique_together = ("habit", "date")
        ordering = ["-date"]
        db_table = "habits_habitrecord"

    def __str__(self):
        return f"{self.habit.title} — {self.date}"
