from django.urls import path
from . import views

app_name = 'exercises'

urlpatterns = [
    path('exercises/', views.list_exercises, name='list'),
    path('exercises/add/', views.add_exercise, name='add'),
    path('exercises/create/', views.create_exercise, name='create'),
    path('exercises/<int:id>/edit/', views.edit_exercise, name='edit'),
    path('exercises/<int:id>/update/', views.update_exercise, name='update'),
    path('exercises/<int:id>/delete/', views.remove_exercise, name='delete'),
]