from django.urls import path
from . import views

app_name = "metrics"

urlpatterns = [
    # Listagem de treinos
    path("metrics/", views.list_sessions, name="list"),

    # Criar novo treino (com suporte a ?routine=<id> para pré-carregar)
    path("metrics/create/", views.create_session, name="create"),

    # Detalhe, editar e excluir uma sessão
    path("metrics/<int:id>/", views.session_detail, name="session_detail"),
    path("metrics/<int:id>/edit/", views.edit_session, name="edit"),
    path("metrics/<int:id>/delete/", views.delete_session, name="delete"),
]
