from django import forms
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .models import WorkoutSession, WorkoutExercise, WorkoutSet
# Ajuste os imports abaixo se os apps tiverem nomes diferentes no seu projeto
from routines.models import Routine, RoutineExercise


# =========================================================
# Forms simples para a sessão (usados no create/edit)
# =========================================================
class WorkoutSessionForm(forms.ModelForm):
    class Meta:
        model = WorkoutSession
        fields = ["date", "duration", "routine", "routine_name", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "duration": forms.NumberInput(attrs={"min": 0, "class": "form-control"}),
            "routine": forms.Select(attrs={"class": "form-control"}),
            "routine_name": forms.TextInput(attrs={"class": "form-control"}),
            "notes": forms.Textarea(attrs={"rows": 3, "class": "form-control"}),
        }


# =========================================================
# LISTAGEM DE SESSÕES
# =========================================================
@login_required
def list_sessions(request):
    """
    Lista todos os treinos do usuário logado com métricas simples.
    """
    sessions = (
        WorkoutSession.objects
        .filter(user=request.user)
        .prefetch_related("exercises__sets")
        .order_by("-date", "-id")
    )

    # Métricas simples para o topo
    def _session_volume(sess: WorkoutSession) -> float:
        # se o model já tiver .total_volume, use-o; senão calcule aqui
        try:
            return sess.total_volume
        except AttributeError:
            return sum(s.weight * s.reps for s in WorkoutSet.objects.filter(exercise__session=sess))

    total_sessions = sessions.count()
    total_duration = sum(s.duration for s in sessions)
    total_volume = sum(_session_volume(s) for s in sessions)

    return render(request, "metrics/list.html", {
        "sessions": sessions,
        "total_sessions": total_sessions,
        "total_duration": total_duration,
        "total_volume": total_volume,
    })


# =========================================================
# CRIAR SESSÃO (com pré-carregamento por rotina)
# =========================================================
@login_required
@transaction.atomic
def create_session(request):
    """
    GET:
      - sem parâmetros: form vazio;
      - ?routine=<id>: carrega a rotina do usuário e envia exercises pré-configurados.
    POST:
      - cria WorkoutSession + WorkoutExercise + WorkoutSet a partir dos arrays do formulário.
    """
    routine = None
    routine_exercises = None

    # Pré-carrega exercícios de uma rotina se vier ?routine=<id>
    routine_id = request.GET.get("routine")
    if routine_id:
        routine = get_object_or_404(Routine, id=routine_id, user=request.user)
        routine_exercises = (
            RoutineExercise.objects
            .filter(routine=routine)
            .select_related("exercise")
            .order_by("order", "id")
        )

    if request.method == "POST":
        form = WorkoutSessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.user = request.user
            session.save()

            # Arrays vindos do template (um bloco por exercício)
            # Para cada exercício, o template manda:
            #   - exercise_id[] (oculto se veio da rotina) OU exercise_name[] (novo texto)
            #   - notes_ex[]
            #   - para os sets: set_number_<idx>[], weight_<idx>[], reps_<idx>[], completed_<idx>[]
            exercise_ids = request.POST.getlist("exercise_id[]")
            exercise_names = request.POST.getlist("exercise_name[]")
            exercise_notes = request.POST.getlist("notes_ex[]")

            # Garantia de alinhamento por índice
            total_exercises = max(len(exercise_ids), len(exercise_names), len(exercise_notes))
            for ex_idx in range(total_exercises):
                ex_id = exercise_ids[ex_idx] if ex_idx < len(exercise_ids) else ""
                ex_name = exercise_names[ex_idx] if ex_idx < len(exercise_names) else ""
                ex_note = exercise_notes[ex_idx] if ex_idx < len(exercise_notes) else ""

                # Cria o WorkoutExercise (exercise FK é opcional aqui; depende do seu model Exercise ser obrigatório ou não)
                ex_obj = WorkoutExercise.objects.create(
                    session=session,
                    exercise_id=(int(ex_id) if ex_id else None),
                    notes=ex_note or "",
                )

                # Conjunto de sets para esse exercício (indexados por ex_idx)
                set_numbers = request.POST.getlist(f"set_number_{ex_idx}[]")
                weights = request.POST.getlist(f"weight_{ex_idx}[]")
                reps = request.POST.getlist(f"reps_{ex_idx}[]")
                completed_arr = request.POST.getlist(f"completed_{ex_idx}[]")

                # Observação sobre checkboxes:
                # - Para cada linha marcada, o browser envia "on"; linhas desmarcadas não aparecem.
                # - Vamos considerar 'completed' True se houver um "on" correspondente à posição (fallback: se a lista
                #   for menor, assume False).
                for i, n in enumerate(set_numbers):
                    if not str(n).strip():
                        continue
                    w = float(weights[i]) if i < len(weights) and weights[i] else 0.0
                    r = int(reps[i]) if i < len(reps) and reps[i] else 0
                    done = False
                    # Se houver a mesma quantidade de checkboxes que linhas, pareamos por índice
                    if len(completed_arr) > i:
                        done = completed_arr[i] in ("on", "true", "True", "1")
                    # Se não, mantém False (não marcado)
                    WorkoutSet.objects.create(
                        exercise=ex_obj,
                        set_number=int(n),
                        weight=w,
                        reps=r,
                        completed=done,
                    )

            return redirect("metrics:list")

        # Form inválido → reexibe (mantém rotina e exercícios, se houver)
        return render(request, "metrics/create.html", {
            "form": form,
            "routine": routine,
            "routine_exercises": routine_exercises,
        })

    # GET
    initial = {}
    if routine:
        initial["routine"] = routine
        initial["routine_name"] = routine.name
    form = WorkoutSessionForm(initial=initial)

    return render(request, "metrics/create.html", {
        "form": form,
        "routine": routine,
        "routine_exercises": routine_exercises,
    })


# =========================================================
# DETALHE DA SESSÃO
# =========================================================
@login_required
def session_detail(request, id: int):
    session = get_object_or_404(WorkoutSession, id=id, user=request.user)
    exercises = (
        session.exercises
        .select_related("exercise")
        .prefetch_related("sets")
        .all()
    )
    return render(request, "metrics/session_detail.html", {
        "session": session,
        "exercises": exercises,
    })


# =========================================================
# EDITAR SESSÃO (interface simples)
# =========================================================
@login_required
@transaction.atomic
def edit_session(request, id: int):
    """
    Edita apenas os campos da sessão (data, duração, rotina/nome, notas).
    Para alterar exercícios/séries, prefira excluir e recriar, ou expanda aqui conforme necessidade.
    """
    session = get_object_or_404(WorkoutSession, id=id, user=request.user)

    if request.method == "POST":
        form = WorkoutSessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            return redirect("metrics:session_detail", id=session.id)
        return render(request, "metrics/edit.html", {"form": form, "session": session})

    form = WorkoutSessionForm(instance=session)
    return render(request, "metrics/edit.html", {"form": form, "session": session})


# =========================================================
# EXCLUIR SESSÃO
# =========================================================
@login_required
@transaction.atomic
def delete_session(request, id: int):
    session = get_object_or_404(WorkoutSession, id=id, user=request.user)
    if request.method == "POST":
        session.delete()
        return redirect("metrics:list")
    # Se vier por GET, manda para o detalhe (ou poderia exibir um modal de confirmação)
    return redirect("metrics:session_detail", id=session.id)
