from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import TicketViewSet, ClienteTicketViewSet

app_name = 'api'
router = DefaultRouter()
router.register(r'tickets', TicketViewSet, basename='ticket')
router.register(r'clientes', ClienteTicketViewSet, basename='clientes')
urlpatterns = router.urls