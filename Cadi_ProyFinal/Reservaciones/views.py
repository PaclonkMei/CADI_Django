import json
from datetime import datetime
from django.http import JsonResponse
from django.shortcuts import render
from .models import Reservacion
from Usuarios.models import Usuario

def crear_reservacion(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except Exception as e:
            return JsonResponse({"success": False, "error": "Error al leer los datos."})
        fecha = data.get('fecha')
        area = data.get('area')
        lugar_equipo = data.get('lugar_equipo')
        hora = data.get('hora')
        if not (fecha and area and lugar_equipo and hora):
            return JsonResponse({"success": False, "error": "Faltan datos para la reservación."})
        # Convertir la hora de formato "8:00 AM" a un objeto time en formato 24hs
        try:
            hora_time = datetime.strptime(hora, "%I:%M %p").time()
        except Exception as e:
            return JsonResponse({"success": False, "error": "El formato de hora es inválido. Use '8:00 AM'."})
        # Obtenemos el usuario a partir de la sesión
        matricula = request.session.get('matricula')
        try:
            owner = Usuario.objects.get(matricula=matricula)
        except Usuario.DoesNotExist:
            return JsonResponse({"success": False, "error": "Usuario no encontrado."})
        # Crear la reservación
        Reservacion.objects.create(
            fecha=fecha,
            area=area,
            lugar_equipo=lugar_equipo,
            hora=hora_time,
            owner=owner
        )
        # Incrementar el número total de reservaciones del usuario
        owner.reservas += 1
        owner.save()
        return JsonResponse({"success": True})
    return render(request, "Consultas.html")

def opciones_disponibles(request):
    area = request.GET.get('area')
    fecha = request.GET.get('fecha')
    hora = request.GET.get('hora')
    if not (area and fecha and hora):
        return JsonResponse({"success": False, "error": "Faltan parámetros"}, status=400)
    try:
        hora_time = datetime.strptime(hora, "%I:%M %p").time()
    except Exception:
        return JsonResponse({"success": False, "error": "Formato de hora inválido. Use '8:00 AM'."}, status=400)
    # Definir opciones base según área
    if "computadoras" in area.lower():
        opciones = [f"PC-{str(i).zfill(2)}" for i in range(1, 21)]
    else:
        opciones = []
        for i in range(1,5):
            for j in range(1,5):
                opciones.append(f"M{i} - Lugar {j}")
    # Filtrar las opciones ya reservadas para la misma área, fecha y hora
    reservadas = Reservacion.objects.filter(area=area, fecha=fecha, hora=hora_time).values_list("lugar_equipo", flat=True)
    disponibles = [opt for opt in opciones if opt not in reservadas]
    return JsonResponse({"success": True, "disponibles": disponibles})

def cancelar_reservacion(request):
    import json
    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except Exception as e:
            return JsonResponse({"success": False, "error": "Error al leer los datos."})
        res_id = data.get("res_id")
        if not res_id:
            return JsonResponse({"success": False, "error": "ID de reservación no proporcionado."})
        matricula = request.session.get("matricula")
        try:
            usuario = Usuario.objects.get(matricula=matricula)
        except Usuario.DoesNotExist:
            return JsonResponse({"success": False, "error": "Usuario no autenticado."})
        try:
            reservacion = Reservacion.objects.get(id=res_id, owner=usuario)
            # Incrementar el número de faltas del usuario
            usuario.faltas += 1
            usuario.save()
            reservacion.delete()
            return JsonResponse({"success": True})
        except Reservacion.DoesNotExist:
            return JsonResponse({"success": False, "error": "Reservación no encontrada."})
    return JsonResponse({"success": False, "error": "Método no permitido."})

def consultas(request):
    # Obtener el usuario logueado
    usuario = request.user

    # Obtener las reservaciones del usuario logueado
    reservaciones = Reservacion.objects.filter(owner=usuario.matricula).select_related('owner')

    # Pasar los datos al contexto
    context = {
        'reservaciones': reservaciones,
        'usuario': usuario,
        'faltas': usuario.faltas,
    }
    return render(request, 'Consultas.html', context)
