from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    model = CustomUser

    def group_name(self, obj):
        return ", ".join([g.name for g in obj.groups.all()]) or "Sin grupo"
    group_name.short_description = "Grupo"

    list_display = ('username', 'email', 'registration_date', 'is_blocked', 'group_name', 'is_staff')
    list_editable = ('is_blocked',)
    search_fields = ('username', 'email', 'groups__name')
    ordering = ('registration_date', 'username', 'email')
    list_filter = ('is_blocked', 'groups')

    # Mostrar como solo lectura
    readonly_fields = ('registration_date',)

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Información personal', {'fields': ('profile_picture', 'is_blocked')}),  # ← sin registration_date aquí
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas importantes', {'fields': ('last_login', 'date_joined', 'registration_date')}),  # ← aquí sí, pero como readonly
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )


admin.site.register(CustomUser, CustomUserAdmin)
