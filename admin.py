from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Habit, HabitRecord


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_staff', 'date_joined')


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'frequency', 'status', 'created_at')
    list_filter = ('frequency', 'status')
    search_fields = ('title', 'user__username')


@admin.register(HabitRecord)
class HabitRecordAdmin(admin.ModelAdmin):
    list_display = ('habit', 'date', 'comment')
    list_filter = ('date',)