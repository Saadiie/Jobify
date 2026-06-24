from django.contrib import admin
from .models import Company, Skill, Job, JobSkill, Application

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'job_type', 'is_active', 'created_at']
    list_filter = ['job_type', 'is_active']

@admin.register(JobSkill)
class JobSkillAdmin(admin.ModelAdmin):
    list_display = ['job', 'skill', 'level', 'is_required']

admin.site.register(Company)
admin.site.register(Skill)
admin.site.register(Application)
