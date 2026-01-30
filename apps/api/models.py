from django.db import models
from apps.cuentas.models import Usuario
# Create your models here.

class auto(models.Model):
    propietario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='autos_cliente')
    patente = models.CharField(max_length=50 , unique=True)
    modelo = models.CharField(max_length=100)
    año = models.IntegerField(null=True, blank=True)
    descripcion = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = 'Auto'
        verbose_name_plural = 'Autos'

    def __str__(self):
        return f"{self.modelo} - {self.propietario}"


class tickets(models.Model):
    ESTADOS_CHOICES = [
        ('abierto', 'Abierto'),
        ('en_progreso', 'En Progreso'),
        ('finalizado', 'Finalizado'),
        ('cerrado', 'Cerrado'),
        ('cancelado', 'Cancelado'),
    ]
    titulo = models.CharField(max_length=100)
    descripcion = models.TextField()
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)
    estado = models.CharField(max_length=50, choices=ESTADOS_CHOICES, default='Abierto')
    prioridad = models.CharField(max_length=50, default='Media')
    creado_por = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='tickets_creados')
    asignado_a = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='tickets_asignados', null=True, blank=True)
    cliente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='tickets_cliente', null=True, blank=True)

    class Meta:
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'

    def crear_ticket(self, titulo, descripcion, creado_por, cliente=None, prioridad='Media'):
        ticket = tickets.objects.create(
            titulo=titulo,
            descripcion=descripcion,
            creado_por=creado_por,
            cliente=cliente,
            prioridad=prioridad
        )

    def crear_bitacora(self, creado_por, accion, descripcion):
        bitacora.objects.create(
            creado_por=creado_por,
            ticket=self,
            accion=accion,
            descripcion=descripcion
        )

    def __str__(self):
        return self.titulo

class acciones_ticket(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = 'Accion Ticket'
        verbose_name_plural = 'Acciones Ticket'

    def __str__(self):
        return self.nombre
    
class bitacora(models.Model):
    creado_por = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='bitacoras_creadas')
    ticket = models.ForeignKey(tickets, on_delete=models.CASCADE, related_name='bitacora')
    accion = models.ForeignKey(acciones_ticket, on_delete=models.CASCADE)
    descripcion = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    valor=models.IntegerField(null=True)

    class Meta:
        verbose_name = 'Bitacora'
        verbose_name_plural = 'Bitacoras'

    def __str__(self):
        return f"{self.accion} - {self.fecha_creacion}"
    
