from django.db import models
from django.contrib.auth.hashers import make_password

class Usuario(models.Model):
    matricula = models.IntegerField(primary_key=True)
    password = models.CharField(max_length=128)
    nombre = models.CharField(max_length=255)
    asistencias = models.IntegerField(default=0)
    faltas = models.IntegerField(default=0)
    reservas = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # Encriptar la contraseña si aún no parece encriptada
        if self.password and not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.matricula})"