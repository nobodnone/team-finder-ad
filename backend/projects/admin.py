from django.contrib import admin
from django.contrib.admin import display
from .models import Project, Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner', 'status', 'created_at', 'participants_count')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'description', 'owner__email')
    filter_horizontal = ('participants', 'skills')

    @display(description='Количество участников')
    def participants_count(self, obj):
        return obj.participants.count()
