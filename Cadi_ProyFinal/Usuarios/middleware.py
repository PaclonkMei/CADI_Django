# filepath: Cadi_ProyFinal/Usuarios/middleware.py
from django.shortcuts import redirect
from django.urls import reverse
from Usuarios.models import Usuario
from Administrador.models import Administrador

class SessionValidationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        login_path = reverse('login')
        # Omitir validación si se accede a Login, a static o al panel admin
        if request.path == login_path or request.path.startswith('/static/') or request.path.startswith('/admin/'):
            return self.get_response(request)

        matricula = request.session.get('matricula')
        admin_username = request.session.get('admin_username')

        if matricula:
            try:
                Usuario.objects.get(matricula=matricula)
                return self.get_response(request)
            except Usuario.DoesNotExist:
                pass

        if admin_username:
            try:
                Administrador.objects.get(username=admin_username)
                return self.get_response(request)
            except Administrador.DoesNotExist:
                pass

        request.session.flush()
        return redirect('login')