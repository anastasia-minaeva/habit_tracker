from rest_framework import viewsets, generics, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from datetime import date, timedelta

from .models import Habit, HabitRecord
from .serializers import (
    HabitSerializer,
    HabitRecordSerializer,
    StatsSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


class IsAdminUser(permissions.BasePermission):
    """Разрешение только для администраторов (is_staff=True)."""

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.is_staff
        )


class RegisterView(generics.CreateAPIView):
    """Регистрация нового пользователя. Доступ — анонимный."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class HabitViewSet(viewsets.ModelViewSet):
    """
    CRUD-операции над привычками.
    Пользователь работает исключительно со своими привычками
    благодаря фильтрации в get_queryset().
    """

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["get"], url_path="statistics")
    def statistics(self, request, pk=None):
        """Возвращает статистику по одной привычке за последние 30 дней."""
        habit = self.get_object()
        today = date.today()
        period_days = 30
        start_date = today - timedelta(days=period_days - 1)

        records = HabitRecord.objects.filter(
            habit=habit, date__gte=start_date, date__lte=today
        ).order_by("date")

        total_records = records.count()

        if habit.frequency == Habit.Frequency.DAILY:
            expected = period_days
        else:
            expected = period_days // 7

        success_rate = (
            round((total_records / expected * 100), 2) if expected > 0 else 0.0
        )

        all_records = HabitRecord.objects.filter(habit=habit).order_by("date")
        current_streak, max_streak = self._calculate_streaks(all_records)

        data = {
            "habit_id": habit.id,
            "habit_title": habit.title,
            "frequency": habit.frequency,
            "total_records": total_records,
            "success_rate": success_rate,
            "current_streak": current_streak,
            "max_streak": max_streak,
            "period_days": period_days,
        }
        serializer = StatsSerializer(data)
        return Response(serializer.data)

    @staticmethod
    def _calculate_streaks(records_qs):
        """Вычисляет текущую и максимальную серии выполнения."""
        dates = sorted(records_qs.values_list("date", flat=True))
        if not dates:
            return 0, 0

        today = date.today()
        current_streak = 0
        check_date = today

        for d in sorted(dates, reverse=True):
            if d == check_date:
                current_streak += 1
                check_date -= timedelta(days=1)
            elif d < check_date:
                break

        max_streak = 1
        streak = 1
        for i in range(1, len(dates)):
            if (dates[i] - dates[i - 1]).days == 1:
                streak += 1
                if streak > max_streak:
                    max_streak = streak
            else:
                streak = 1

        return current_streak, max_streak


class HabitRecordViewSet(viewsets.ModelViewSet):
    """
    Управление записями выполнения.
    Вложенный ресурс: /api/habits/{habit_pk}/records/.
    """

    serializer_class = HabitRecordSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def _get_habit(self):
        return get_object_or_404(
            Habit, pk=self.kwargs["habit_pk"], user=self.request.user
        )

    def get_queryset(self):
        habit = self._get_habit()
        return HabitRecord.objects.filter(habit=habit)

    def perform_create(self, serializer):
        habit = self._get_habit()
        serializer.save(habit=habit)


class AllStatisticsView(APIView):
    """Сводная статистика по всем активным привычкам пользователя."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        habits = Habit.objects.filter(user=request.user, status=Habit.Status.ACTIVE)
        result = []
        for habit in habits:
            total = HabitRecord.objects.filter(habit=habit).count()
            result.append(
                {
                    "habit_id": habit.id,
                    "habit_title": habit.title,
                    "frequency": habit.frequency,
                    "total_records": total,
                    "success_rate": 0.0,
                    "current_streak": 0,
                    "max_streak": 0,
                    "period_days": 30,
                }
            )
        return Response(result)


class AdminUserViewSet(viewsets.ModelViewSet):
    """
    Управление пользователями — только для администраторов.
    Возвращает 403, если is_staff=False.
    """

    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]
