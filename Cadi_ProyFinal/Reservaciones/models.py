from django.db import models
from Usuarios.models import Usuario

class Reservacion(models.Model):
    id = models.AutoField(primary_key=True)
    fecha = models.DateField()
    area = models.CharField(max_length=255)
    lugar_equipo = models.CharField(max_length=255)
    hora = models.TimeField()
    owner = models.ForeignKey(Usuario, on_delete=models.CASCADE)

    def __str__(self):
        return f"Reservación {self.id} - Usuario {self.owner}"