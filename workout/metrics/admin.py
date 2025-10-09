from django.contrib import admin
from .models import WorkoutSession, WorkoutExercise, WorkoutSet

class WorkoutSetInline(admin.TabularInline):
    model = WorkoutSet
    extra = 0

class WorkoutExerciseInline(admin.StackedInline):
    model = WorkoutExercise
    extra = 0
    show_change_link = True

@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "date", "routine", "duration", "exercises_count", "total_volume")
    list_filter = ("user", "date", "routine")
    search_fields = ("id", "routine_name", "notes")
    inlines = [WorkoutExerciseInline]

@admin.register(WorkoutExercise)
class WorkoutExerciseAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "exercise", "volume")
    list_filter = ("exercise",)
    search_fields = ("exercise__name",)
    inlines = [WorkoutSetInline]

@admin.register(WorkoutSet)
class WorkoutSetAdmin(admin.ModelAdmin):
    list_display = ("id", "exercise", "set_number", "weight", "reps", "completed", "volume")
    list_filter = ("completed",)
    search_fields = ("exercise__exercise__name",)
