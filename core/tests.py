from django.test import TestCase

from .models import Task


class TaskOrganizerTests(TestCase):
	def setUp(self):
		self.task = Task.objects.create(title='Preparar informe')

	def test_dashboard_is_public(self):
		response = self.client.get('/')
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Mis tareas')

	def test_dashboard_shows_shared_tasks(self):
		Task.objects.create(title='Otra tarea compartida')
		response = self.client.get('/')
		self.assertContains(response, 'Preparar informe')
		self.assertContains(response, 'Otra tarea compartida')

	def test_anonymous_visitor_can_create_task(self):
		response = self.client.post('/tareas/nueva/', {
			'title': 'Nueva tarea',
			'description': '',
			'priority': Task.Priority.HIGH,
			'status': Task.Status.TODO,
			'due_date': '',
		})
		self.assertRedirects(response, '/')
		self.assertTrue(Task.objects.filter(title='Nueva tarea').exists())

	def test_anonymous_visitor_can_edit_task(self):
		response = self.client.get(f'/tareas/{self.task.id}/editar/')
		self.assertEqual(response.status_code, 200)
		response = self.client.post(f'/tareas/{self.task.id}/editar/', {
			'title': 'Informe actualizado',
			'description': 'Revisado',
			'priority': Task.Priority.HIGH,
			'status': Task.Status.IN_PROGRESS,
			'due_date': '',
		})
		self.assertRedirects(response, '/')
		self.task.refresh_from_db()
		self.assertEqual(self.task.title, 'Informe actualizado')
		self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

	def test_legacy_login_url_redirects_to_public_dashboard(self):
		self.assertRedirects(self.client.get('/cuenta/entrar/?next=/'), '/')

	def test_account_routes_are_removed(self):
		self.assertEqual(self.client.get('/cuenta/registro/').status_code, 404)
		self.assertEqual(self.client.get('/cuenta/salir/').status_code, 404)
		self.assertEqual(self.client.get('/admin/').status_code, 404)

	def test_toggle_reactivates_completed_tasks(self):
		self.assertEqual(self.client.get(f'/tareas/{self.task.id}/completar/').status_code, 405)
		self.client.post(f'/tareas/{self.task.id}/completar/')
		self.task.refresh_from_db()
		self.assertEqual(self.task.status, Task.Status.DONE)
		self.client.post(f'/tareas/{self.task.id}/completar/')
		self.task.refresh_from_db()
		self.assertEqual(self.task.status, Task.Status.TODO)

	def test_delete_task_requires_post(self):
		self.assertEqual(self.client.get(f'/tareas/{self.task.id}/eliminar/').status_code, 405)
		self.client.post(f'/tareas/{self.task.id}/eliminar/')
		self.assertFalse(Task.objects.filter(id=self.task.id).exists())

	def test_status_filter_and_search(self):
		Task.objects.create(title='Llamar proveedor', status=Task.Status.IN_PROGRESS)
		response = self.client.get('/', {'estado': Task.Status.IN_PROGRESS})
		self.assertContains(response, 'Llamar proveedor')
		self.assertNotContains(response, 'Preparar informe')
		response = self.client.get('/', {'q': 'proveedor'})
		self.assertContains(response, 'Llamar proveedor')
		self.assertNotContains(response, 'Preparar informe')

	def test_created_task_persists_between_requests(self):
		response = self.client.post('/tareas/nueva/', {
			'title': 'Tarea persistente',
			'description': '',
			'priority': Task.Priority.MEDIUM,
			'status': Task.Status.TODO,
			'due_date': '',
		})
		self.assertRedirects(response, '/')
		self.assertContains(self.client.get('/'), 'Tarea persistente')

	def test_toggle_does_not_redirect_to_an_external_url(self):
		response = self.client.post(f'/tareas/{self.task.id}/completar/', {'next': 'https://example.com'})
		self.assertRedirects(response, '/', fetch_redirect_response=False)
