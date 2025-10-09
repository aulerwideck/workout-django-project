from collections import defaultdict
from datetime import timedelta
from django.db.models import Sum, F, FloatField, IntegerField
from django.db.models.functions import Cast
from django.utils import timezone

from .models import WorkoutSession, WorkoutExercise, WorkoutSet

def user_overview_metrics(user, weeks=8):
    """
    Retorna métricas gerais do usuário para o painel.
    """
    qs_sessions = WorkoutSession.objects.filter(user=user)

    total_sessions = qs_sessions.count()
    total_duration = qs_sessions.aggregate(s=Sum("duration"))["s"] or 0

    # volume total (soma peso*reps de todos os sets do usuário)
    qs_sets = WorkoutSet.objects.filter(exercise__session__user=user)
    total_volume = sum(s.weight * s.reps for s in qs_sets)

    # frequência semanal (últimas N semanas)
    end = timezone.localdate()
    start = end - timedelta(weeks=weeks)
    weekly = defaultdict(int)
    for s in qs_sessions.filter(date__gte=start, date__lte=end):
        year, week, _ = s.date.isocalendar()
        weekly[(year, week)] += 1
    weekly_freq = [
        {"year": y, "week": w, "sessions": c}
        for (y, w), c in sorted(weekly.items())
    ]

    return {
        "total_sessions": total_sessions,
        "total_duration": total_duration,
        "total_volume": total_volume,
        "weekly_freq": weekly_freq,
    }


def best_sets_by_exercise(user, limit=5):
    """
    Retorna melhores sets por exercício (maior Epley 1RM estimado).
    """
    best = {}
    sets = (
        WorkoutSet.objects
        .filter(exercise__session__user=user)
        .select_related("exercise__exercise")
        .order_by("exercise__exercise_id")
    )
    for s in sets:
        ex = s.exercise.exercise
        score = s.epley_1rm
        if ex.id not in best or score > best[ex.id]["score"]:
            best[ex.id] = {
                "exercise_id": ex.id,
                "exercise_name": ex.name,
                "score": round(score, 2),
                "weight": s.weight,
                "reps": s.reps,
                "session_id": s.exercise.session_id,
            }
    # top-N
    return sorted(best.values(), key=lambda x: x["score"], reverse=True)[:limit]


def last_sessions(user, limit=10):
    return (
        WorkoutSession.objects
        .filter(user=user)
        .order_by("-date", "-id")[:limit]
    )
