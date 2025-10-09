from django.db import models
from django.contrib.auth.models import User
from exercises.models import Exercise  # ajuste o caminho conforme seu projeto
class WeekDay(models.TextChoices):
    SEGUNDA = "Segunda", "Segunda"
    TERCA   = "Terça",   "Terça"
    QUARTA  = "Quarta",  "Quarta"
    QUINTA  = "Quinta",  "Quinta"
    SEXTA   = "Sexta",   "Sexta"
    SABADO  = "Sábado",  "Sábado"
    DOMINGO = "Domingo", "Domingo"

class Routine(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="routines")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    # armazenado como "Segunda,Quarta,Sexta"
    days = models.CharField(max_length=120, blank=True, help_text="Dias separados por vírgula")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    # Helpers práticos
    @property
    def days_list(self):
        return [d for d in self.days.split(",") if d] if self.days else []

    def set_days_from_list(self, days_list):
        self.days = ",".join(days_list or [])

class RoutineExercise(models.Model):
    routine = models.ForeignKey(Routine, on_delete=models.CASCADE, related_name="routine_exercises")
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT, related_name="in_routines")
    sets = models.PositiveSmallIntegerField()
    reps = models.CharField(max_length=20)  # "10-12", "10" ou "30s"
    rest = models.PositiveSmallIntegerField(help_text="Descanso (s)")
    notes = models.TextField(blank=True)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.routine.name} • {self.exercise.name}"