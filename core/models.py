from django.db import models


class Task(models.Model):
	class Status(models.TextChoices):
		TODO = 'todo', 'Por hacer'
		IN_PROGRESS = 'in_progress', 'En curso'
		DONE = 'done', 'Completada'

	class Priority(models.TextChoices):
		LOW = 'low', 'Baja'
		MEDIUM = 'medium', 'Media'
		HIGH = 'high', 'Alta'

	title = models.CharField('título', max_length=160)
	description = models.TextField('descripción', blank=True)
	status = models.CharField('estado', max_length=12, choices=Status.choices, default=Status.TODO)
	priority = models.CharField('prioridad', max_length=8, choices=Priority.choices, default=Priority.MEDIUM)
	due_date = models.DateField('fecha límite', null=True, blank=True)
	created_at = models.DateTimeField('creada el', auto_now_add=True)
	updated_at = models.DateTimeField('actualizada el', auto_now=True)

	class Meta:
		ordering = ('status', 'due_date', '-created_at')
		verbose_name = 'tarea'
		verbose_name_plural = 'tareas'

	def __str__(self):
		return self.title
