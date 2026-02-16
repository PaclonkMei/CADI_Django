# filepath: Cadi_ProyFinal/Usuarios/views.py
import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import check_password, make_password
from Usuarios.models import Usuario
from Administrador.models import Administrador

def login(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            matricula = data.get('matricula')
            password = data.get('password')
        except Exception as e:
            return JsonResponse({"success": False, "error": "Error al leer los datos."})

        if not matricula or not password:
            return JsonResponse({"success": False, "error": "Llene todos los campos."})

        if not matricula.isdigit():
            return JsonResponse({"success": False, "error": "El número debe contener sólo dígitos."})

        matricula_int = int(matricula)

        # Intentar autenticar como estudiante
        try:
            usuario = Usuario.objects.get(matricula=matricula_int)
            if not usuario.password.startswith("pbkdf2_"):
                usuario.password = make_password(usuario.password)
                usuario.save()
            if check_password(password, usuario.password):
                request.session['matricula'] = usuario.matricula
                request.session['is_admin'] = False
                return JsonResponse({"success": True, "redirect": "/inicio/"})
        except Usuario.DoesNotExist:
            pass

        # Intentar autenticar como administrador
        try:
            admin = Administrador.objects.get(username=matricula_int)
            if not admin.password.startswith("pbkdf2_"):
                admin.password = make_password(admin.password)
                admin.save()
            if check_password(password, admin.password):
                request.session['admin_username'] = admin.username
                request.session['is_admin'] = True
                return JsonResponse({"success": True, "redirect": "/admin/"})
        except Administrador.DoesNotExist:
            pass

        return JsonResponse({"success": False, "error": "Usuario o contraseña incorrectos."})

    return render(request, 'Login.html')

def logout(request):
    request.session.flush()
    return redirect('login')