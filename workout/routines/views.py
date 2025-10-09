from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RoutineForm, RoutineExerciseFormSet
from .models import Routine

# LIST
@login_required
def list_routines(request):
    routines = Routine.objects.filter(user=request.user)
    return render(request, "routines/list.html", {"routines": routines})

# ADD (form vazio)
@login_required
def add_routine(request):
    form = RoutineForm()
    formset = RoutineExerciseFormSet()
    return render(request, "routines/create.html", {"form": form, "formset": formset})

# CREATE (POST)
@login_required
@transaction.atomic
def create_routine(request):
    if request.method == "POST":
        form = RoutineForm(request.POST)
        formset = RoutineExerciseFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            routine = form.save(commit=False)
            routine.user = request.user
            routine.save()
            form.save_m2m()  # (não há m2m, mas é safe se você adicionar futuramente)

            formset.instance = routine
            formset.save()
            return redirect("routines:list")
        else:
            return render(request, "routines/create.html", {"form": form, "formset": formset})
    else:
        return redirect("routines:add")

# REMOVE (POST)
@login_required
@transaction.atomic
def remove_routine(request, id):
    routine = get_object_or_404(Routine, id=id, user=request.user)
    if request.method == "POST":
        routine.delete()
        return redirect("routines:list")

# EDIT (GET)
@login_required
def edit_routine(request, id):
    routine = get_object_or_404(Routine, id=id, user=request.user)
    form = RoutineForm(instance=routine)
    formset = RoutineExerciseFormSet(instance=routine)
    return render(request, "routines/edit.html", {"form": form, "formset": formset, "routine": routine})

# UPDATE (POST)
@login_required
@transaction.atomic
def update_routine(request, id):
    routine = get_object_or_404(Routine, id=id, user=request.user)

    if request.method == "POST":
        form = RoutineForm(request.POST, instance=routine)
        formset = RoutineExerciseFormSet(request.POST, instance=routine)

        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            return redirect("routines:list")
    else:
        form = RoutineForm(instance=routine)
        formset = RoutineExerciseFormSet(instance=routine)

    return render(request, "routines/edit.html", {"form": form, "formset": formset, "routine": routine})
