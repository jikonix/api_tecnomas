from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

class Roles(models.Model):
    nombre = models.CharField(max_length=50)
    descripcion = models.TextField(null=True, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.nombre

class Usuario(AbstractUser):
    numero_telefono = models.CharField(max_length=15, null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    roles= models.ManyToManyField(Roles, related_name='usuarios')
    reiniciar_contraseña = models.BooleanField(default=False)
    
    def tiene_rol(self, rol_nombre):
        return self.roles.filter(nombre=rol_nombre).exists()
    
    def __str__(self):
        return self.username

