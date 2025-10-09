from django.db import models
from django.contrib.auth.models import User

class ExerciseCategory(models.TextChoices):
    FORCA = "Força", "Força"
    CARDIO = "Cardio", "Cardio"
    FLEXIBILIDADE = "Flexibilidade", "Flexibilidade"
    FUNCIONAL = "Funcional", "Funcional"

class MuscleGroup(models.TextChoices):
    PEITO = "Peito", "Peito"
    COSTAS = "Costas", "Costas"
    OMBROS = "Ombros", "Ombros"
    BICEPS = "Bíceps", "Bíceps"
    TRICEPS = "Tríceps", "Tríceps"
    PERNAS = "Pernas", "Pernas"
    ABDOMEN = "Abdômen", "Abdômen"
    GLUTEOS = "Glúteos", "Glúteos"
    PANTURRILHA = "Panturrilha", "Panturrilha"
    ANTEBRACO = "Antebraço", "Antebraço"
    CORPO_TODO = "Corpo Todo", "Corpo Todo"

class Equipment(models.TextChoices):
    BARRA = "Barra", "Barra"
    HALTERES = "Halteres", "Halteres"
    MAQUINA = "Máquina", "Máquina"
    PESO_CORPORAL = "Peso Corporal", "Peso Corporal"
    KETTLEBELL = "Kettlebell", "Kettlebell"
    ELASTICO = "Elástico", "Elástico"
    TRX = "TRX", "TRX"
    CABO = "Cabo", "Cabo"
    OUTRO = "Outro", "Outro"

class Exercise(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercises')
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=ExerciseCategory.choices)
    muscle_group = models.CharField(max_length=20, choices=MuscleGroup.choices)
    equipment = models.CharField(max_length=20, choices=Equipment.choices)
    description = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(fields=['user', 'name'], name='uniq_exercise_per_user_name'),
        ]

    def __str__(self):
        return self.name
