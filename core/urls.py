from django.urls import path
from django.views.generic.base import RedirectView
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tareas/nueva/', views.task_create, name='task_create'),
    path('tareas/<int:task_id>/editar/', views.task_update, name='task_update'),
    path('tareas/<int:task_id>/completar/', views.task_toggle, name='task_toggle'),
    path('tareas/<int:task_id>/eliminar/', views.task_delete, name='task_delete'),
    path('cuenta/entrar/', RedirectView.as_view(url='/', permanent=False)),
]