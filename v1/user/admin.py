from django.contrib import admin
from .models import User

# Register your models here.

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'phone', 'is_staff', 'email')
    list_filter = ('first_name', 'created_at', 'updated_at')
    search_fields = ('first_name', 'last_name', 'phone')
