from django.contrib import admin
from django.contrib.admin import display
from django.utils.html import format_html
from django.urls import reverse
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'name', 'surname', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff')
    search_fields = ('email', 'name', 'surname')

    @display(description='Проекты')
    def projects_link(self, obj):
        count = obj.owned_projects.count()
        url = reverse('admin:projects_project_changelist') + f'?owner__id__exact={obj.id}'
        return format_html('<a href="{}">{} проектов</a>', url, count)
