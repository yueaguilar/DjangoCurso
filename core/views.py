from django.contrib import messages
from django.db.models import Case, Count, IntegerField, Q, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import TaskForm
from .models import Task


def dashboard(request):
    tasks = Task.objects.all()
    tasks = tasks.order_by(
        Case(
            When(status=Task.Status.TODO, then=Value(0)),
            When(status=Task.Status.IN_PROGRESS, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        ),
        'due_date',
        '-created_at',
    )
    selected_status = request.GET.get('estado', '')
    search = request.GET.get('q', '').strip()

    if selected_status in Task.Status.values:
        tasks = tasks.filter(status=selected_status)
    if search:
        tasks = tasks.filter(Q(title__icontains=search) | Q(description__icontains=search))

    counts = Task.objects.aggregate(
        total=Count('id'),
        todo=Count('id', filter=Q(status=Task.Status.TODO)),
        in_progress=Count('id', filter=Q(status=Task.Status.IN_PROGRESS)),
        done=Count('id', filter=Q(status=Task.Status.DONE)),
    )
    return render(request, 'core/dashboard.html', {
        'tasks': tasks,
        'counts': counts,
        'selected_status': selected_status,
        'search': search,
        'status_choices': Task.Status.choices,
    })


def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'La tarea se ha creado.')
        return redirect('dashboard')
    return render(request, 'core/task_form.html', {'form': form, 'is_edit': False})


def task_update(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    form = TaskForm(request.POST or None, instance=task)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Los cambios se han guardado.')
        return redirect('dashboard')
    return render(request, 'core/task_form.html', {'form': form, 'is_edit': True, 'task': task})


@require_POST
def task_toggle(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.status = Task.Status.TODO if task.status == Task.Status.DONE else Task.Status.DONE
    task.save(update_fields=('status', 'updated_at'))
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('dashboard')


@require_POST
def task_delete(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    messages.success(request, 'La tarea se ha eliminado.')
    return redirect('dashboard')