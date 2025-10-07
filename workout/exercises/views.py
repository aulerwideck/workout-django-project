from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.db.models import Q
from .models import Exercise
from .forms import ExerciseForm
from django.db import transaction

from django.shortcuts import render, redirect, get_object_or_404


@login_required
def list_exercises(request):
    # Busca todas as disciplinas do usuário logado
    exercises = Exercise.objects.filter(owner=request.user)
    return render(request, 'exercises/list.html', {
        'exercises': exercises
    })

@login_required
def add_exercise(request):
    # Cria um formulário vazio, passando o usuário logado para filtrar os calendários
    form = ExerciseForm()
    return render(request, 'exercises/create.html', {
        'form': form,
    })

@login_required
@transaction.atomic
def create_exercise(request):
    if request.method == 'POST':
        form = ExerciseForm(request.POST)
        
        if form.is_valid():
            exercise = form.save(commit=False)
            exercise.owner = request.user
            exercise.save()
            return redirect('exercises:list')
        else:
            return render(request, 'exercises/create.html', {
                'form': form,
            })
    else:
        return redirect('exercises:add')

@login_required
@transaction.atomic
def remove_exercise(request, id):
    exercise = get_object_or_404(Exercise, id=id, owner=request.user)
    
    if request.method == 'POST':
        exercise.delete()
        return redirect('exercises:list')

@login_required
def edit_exercise(request, id):
    exercise = get_object_or_404(Exercise, id=id, owner=request.user)

    form = ExerciseForm(instance=exercise)

    return render(request, 'exercises/edit.html', {
        'form': form,
        'exercise': exercise
    })

@login_required
def update_exercise(request, id):
    exercise = get_object_or_404(Exercise, id=id, owner=request.user)

    #processa o formulario
    if request.method == 'POST':
        form = ExerciseForm(request.POST, instance=exercise)
        if form.is_valid():
            form.save()
            return redirect('exercises:list')
    else:
        form = ExerciseForm(instance=exercise)

    return render(request, 'exercises/edit.html', {
        'form': form,
        'exercise': exercise
    })