from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .serializers import TicketSerializer, BitacoraSerializer, ClienteTicketSerializer, AutoSerializer
from .models import tickets, bitacora
from apps.cuentas.models import Usuario


class TicketViewSet(viewsets.ModelViewSet):
    queryset = tickets.objects.all()
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def asignar(self, request, pk=None):
        ticket = self.get_object()
        usuario_id = request.data.get('usuario_id')
        if not usuario_id:
            return Response({'error': 'usuario_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        from apps.cuentas.models import Usuario
        usuario = get_object_or_404(Usuario, id=usuario_id)
        ticket.asignado_a = usuario
        ticket.save()
        
        
        return Response({'status': 'Ticket asignado'}, status=status.HTTP_200_OK)


    @action(detail=True, methods=['post'])
    def cambiar_estado(self, request, pk=None):
        ticket = self.get_object()
        nuevo_estado = request.data.get('estado')
        if not nuevo_estado:
            return Response({'error': 'estado es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        ticket.estado = nuevo_estado
        ticket.save()
        
        return Response({'status': 'Estado del ticket actualizado'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def agregar_bitacora(self, request, pk=None):
        ticket = self.get_object()
        accion = request.data.get('accion')
        descripcion = request.data.get('descripcion')
        if not accion or not descripcion:
            return Response({'error': 'accion y descripcion son requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        ticket.crear_bitacora(
            creado_por=request.user,
            accion=accion,
            descripcion=descripcion
        )
        
        return Response({'status': 'Entrada de bitacora agregada'}, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def ver_bitacora(self, request, pk=None):
        ticket = self.get_object()
        bitacoras = ticket.bitacora.all()
        serializer = BitacoraSerializer(bitacoras, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    

class ClienteTicketViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = ClienteTicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Usuario.objects.filter(roles__nombre='Cliente')
    
    @action(detail=True, methods=['get'])
    def tickets(self, request, pk=None):
        cliente = self.get_object()
        tickets_cliente = cliente.tickets_cliente.all()
        serializer = TicketSerializer(tickets_cliente, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def autos(self, request, pk=None):
        cliente = self.get_object()
        autos_cliente = cliente.autos_cliente.all()
        serializer = AutoSerializer(autos_cliente, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)