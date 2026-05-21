# habits/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"habits", views.HabitViewSet, basename="habit")
router.register(r"admin/users", views.AdminUserViewSet, basename="admin-users")

urlpatterns = [
    # Регистрация
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path(
        "habits/all-statistics/",
        views.AllStatisticsView.as_view(),
        name="all-statistics",
    ),
    # Вложенные записи выполнения: /api/habits/{habit_pk}/records/
    path(
        "habits/<int:habit_pk>/records/",
        views.HabitRecordViewSet.as_view({"get": "list", "post": "create"}),
        name="habit-records-list",
    ),
    path(
        "habits/<int:habit_pk>/records/<int:pk>/",
        views.HabitRecordViewSet.as_view({"get": "retrieve", "delete": "destroy"}),
        name="habit-records-detail",
    ),
    # Router-маршруты (CRUD для Habit и AdminUser)
    path("", include(router.urls)),
]
