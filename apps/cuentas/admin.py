from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Roles
from apps.api.models import tickets, bitacora, auto
# Register your models here.
class DefaultModelAdmin(admin.ModelAdmin):
    exclude= ["slug"]

class AdministracionUsuario(UserAdmin):
    # Add your custom 'rol' field to the fieldsets so it appears in the admin
    fieldsets = UserAdmin.fieldsets + (
        ('Información de Rol', {'fields': ('roles',)}),
    )
    
    # Optional: adds a nice horizontal filter for the ManyToMany field
    filter_horizontal = ('roles', 'groups', 'user_permissions')
admin.site.register(auto, DefaultModelAdmin)
admin.site.register(tickets, DefaultModelAdmin)
admin.site.register(bitacora, DefaultModelAdmin)
admin.site.register(Usuario, AdministracionUsuario)
admin.site.register(Roles, DefaultModelAdmin)