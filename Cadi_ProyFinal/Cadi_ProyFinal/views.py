from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import authenticate, login as auth_login, logout  # Import logout function
from django.contrib import messages
from Administrador.models import Administrador  # Nuevo import
from Usuarios.models import Usuario
from Reservaciones.models import Reservacion  # Import the Reservacion model

def admin(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'alta':
            # Handle Alta action
            nombre = request.POST.get('nombre_alta')
            clave = request.POST.get('clave_alta')
            contrasena = request.POST.get('contrasena_alta')
            if nombre and clave and contrasena:
                try:
                    Usuario.objects.create(
                        matricula=clave,
                        password=contrasena,
                        nombre=nombre,
                        asistencias=0,
                        faltas=0,
                        reservas=0
                    )
                    messages.success(request, "Usuario creado exitosamente.")
                except Exception as e:
                    messages.error(request, f"Error al crear el usuario: {e}")
            else:
                messages.error(request, "Todos los campos son obligatorios para dar de alta un usuario.")
        
        elif action == 'baja':
            # Handle Baja action
            matricula_baja = request.POST.get('matricula_baja')
            if matricula_baja:
                try:
                    usuario = Usuario.objects.get(matricula=matricula_baja)
                    usuario.delete()
                    messages.success(request, f"Usuario con matrícula {matricula_baja} eliminado exitosamente.")
                except Usuario.DoesNotExist:
                    messages.error(request, f"No se encontró un usuario con la matrícula {matricula_baja}.")
            else:
                messages.error(request, "Debe ingresar una matrícula para eliminar un usuario.")

        elif action in ['cumplida', 'cancelar']:
            reserva_id = request.POST.get('reserva_id')
            try:
                reserva = Reservacion.objects.select_related('owner').get(id=reserva_id)
                usuario = reserva.owner  # Obtener el usuario relacionado directamente
                
                # Actualizar los campos del usuario según la acción
                if action == 'cumplida':
                    usuario.asistencias += 1
                elif action == 'cancelar':
                    usuario.faltas += 1
                
                usuario.reservas -= 1  # Reducir el conteo de reservaciones
                usuario.save()  # Guardar los cambios en el usuario
                
                # Eliminar la reservación
                reserva.delete()
                messages.success(request, f"Reservación {reserva_id} procesada exitosamente.")
            except Reservacion.DoesNotExist:
                messages.error(request, "Error: No se encontró la reservación.")
            except Usuario.DoesNotExist:
                messages.error(request, "Error: No se encontró el usuario asociado a la reservación.")

    # Consultar todos los usuarios y reservaciones
    usuarios = Usuario.objects.order_by("-matricula")
    reservas = Reservacion.objects.select_related('owner').order_by("owner")

    # Calcular estadísticas
    total_usuarios = usuarios.count()
    total_reservas = reservas.count()

    return render(request, "Admin.html", {
        "usuarios": usuarios,
        "reservas": reservas,
        "total_usuarios": total_usuarios,
        "total_reservas": total_reservas
    })

def login(request):
    if request.method == 'POST':
        matricula = request.POST.get('matricula')
        password = request.POST.get('password')
        next_url = request.POST.get('next') or request.GET.get('next')

        if not matricula or not password:
            return render(request, 'Login.html', {'error_message': 'Por favor, llene todos los campos'})

        # Flujo normal para usuario
        if matricula and password:
            return redirect('inicio')
    else:
        next_url = request.GET.get('next', '')
        return render(request, 'Login.html', {'next': next_url})

def inicio(request):
    fecha = request.POST.get('fecha')
    area = request.POST.get('area')
    lugar = request.POST.get('lugar')
    equipo = request.POST.get('equipo')
    hora = request.POST.get('hora')
    usuario = None
    if request.session.get('matricula'):
        try:
            usuario = Usuario.objects.get(matricula=request.session.get('matricula'))
        except Usuario.DoesNotExist:
            usuario = None
    contexto = {}
    if usuario:
        contexto['usuario'] = usuario
    return render(request, "Inicio.html", contexto)

def reglas(request):
    usuario = None
    if request.session.get('matricula'):
        try:
            usuario = Usuario.objects.get(matricula=request.session.get('matricula'))
        except Usuario.DoesNotExist:
            usuario = None
    contexto = {}
    if usuario:
        contexto['usuario'] = usuario
    return render(request, "Reglas.html", contexto)

def consultas(request):
    from Reservaciones.models import Reservacion
    usuario = None
    reservaciones = []
    if request.session.get('matricula'):
        try:
            usuario = Usuario.objects.get(matricula=request.session.get('matricula'))
        except Usuario.DoesNotExist:
            usuario = None
    if usuario:
        reservaciones = Reservacion.objects.filter(owner=usuario)
    contexto = {
        'usuario': usuario,
        'reservaciones': reservaciones,
        'faltas': usuario.faltas if usuario else 0
    }
    return render(request, "Consultas.html", contexto)

def perfil(request):
    usuario = None
    if request.session.get('matricula'):
        try:
            usuario = Usuario.objects.get(matricula=request.session.get('matricula'))
        except Usuario.DoesNotExist:
            usuario = None
    contexto = {}
    if usuario:
        contexto['usuario'] = usuario  # Pasar el usuario al contexto
    return render(request, "Perfil.html", contexto)

def logout_view(request):
    logout(request)  # Clear the session
    return redirect('login')  # Redirect to the login page