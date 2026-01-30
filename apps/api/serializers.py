from rest_framework import serializers
from .models import tickets, bitacora, auto
from apps.cuentas.models import Usuario

class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = tickets
        exclude = ['id', 'creado_en', 'actualizado_en']
    
class BitacoraSerializer(serializers.ModelSerializer):
    class Meta:
        model = bitacora
        exclude = ['id', 'fecha_creacion']

class ClienteTicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
class AutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = auto
        fields = ['patente', 'modelo', 'año', 'descripcion']