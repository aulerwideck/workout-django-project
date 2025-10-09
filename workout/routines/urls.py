# routines/urls.py
from django.urls import path
from . import views

app_name = "routines"

urlpatterns = [
    path("routines/", views.list_routines, name="list"),
    path("routines/add/", views.add_routine, name="add"),
    path("routines/create/", views.create_routine, name="create"),
    path("routines/<int:id>/edit/", views.edit_routine, name="edit"),
    path("routines/<int:id>/update/", views.update_routine, name="update"),
    path("routines/<int:id>/delete/", views.remove_routine, name="delete"),
]
