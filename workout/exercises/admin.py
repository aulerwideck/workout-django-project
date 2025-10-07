from django.contrib import admin
from .models import Exercise

@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'muscle_group', 'equipment', 'owner', 'created_at')
    list_filter = ('category', 'muscle_group', 'equipment')
    search_fields = ('name', 'description')
    ordering = ('name',)