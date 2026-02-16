from django.db import models

class Administrador(models.Model):
    username = models.IntegerField(primary_key=True)
    password = models.CharField(max_length=128)

    def __str__(self):
        return self.username

