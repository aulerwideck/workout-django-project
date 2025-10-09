from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator

class WorkoutSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="workout_sessions")
    routine = models.ForeignKey("routines.Routine", on_delete=models.SET_NULL, null=True, blank=True, related_name="workout_sessions")
    routine_name = models.CharField(max_length=120, blank=True)
    date = models.DateField(default=timezone.localdate)
    duration = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])  # minutos
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"Treino #{self.id} • {self.date}"

    @property
    def total_volume(self):
        # soma de (peso * reps) de todos os sets do treino
        return sum(s.weight * s.reps for s in WorkoutSet.objects.filter(exercise__session=self))

    @property
    def exercises_count(self):
        return self.exercises.count()


class WorkoutExercise(models.Model):
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name="exercises")
    exercise = models.ForeignKey("exercises.Exercise", on_delete=models.PROTECT, related_name="workout_entries")
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.exercise.name} (session {self.session_id})"

    @property
    def volume(self):
        return sum(s.weight * s.reps for s in self.sets.all())


class WorkoutSet(models.Model):
    exercise = models.ForeignKey(WorkoutExercise, on_delete=models.CASCADE, related_name="sets")
    set_number = models.PositiveSmallIntegerField(default=1)
    weight = models.FloatField(default=0, validators=[MinValueValidator(0)])  # kg
    reps = models.PositiveSmallIntegerField(default=0)
    completed = models.BooleanField(default=True)

    class Meta:
        ordering = ["exercise_id", "set_number", "id"]

    def __str__(self):
        return f"{self.exercise.exercise.name} • S{self.set_number} ({self.weight}kg x {self.reps})"

    @property
    def volume(self):
        return self.weight * self.reps

    @property
    def epley_1rm(self):
        # estimativa 1RM (Epley): 1RM ≈ peso * (1 + reps/30)
        return self.weight * (1 + (self.reps / 30.0))
