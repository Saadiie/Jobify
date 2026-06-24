"""
Custom Filters for Job Board API
These are manually written filter classes using DRF's filtering
WITHOUT django-filter package (manual implementation)
"""
from rest_framework.filters import BaseFilterBackend


class JobFilter(BaseFilterBackend):
    """
    Custom filter backend for Job listings.
    Supports: ?skill=Python&level=senior&job_type=remote&location=Lahore&active=true
    """

    def filter_queryset(self, request, queryset, view):
        params = request.query_params

        # Filter by skill name (goes through M2M → JobSkill → Skill)
        skill = params.get('skill')
        if skill:
            queryset = queryset.filter(skills__name__icontains=skill)

        # Filter by skill level (uses through table JobSkill)
        level = params.get('level')
        if level:
            queryset = queryset.filter(job_skills__level=level)

        # Filter by job type
        job_type = params.get('job_type')
        if job_type:
            queryset = queryset.filter(job_type=job_type)

        # Filter by location
        location = params.get('location')
        if location:
            queryset = queryset.filter(location__icontains=location)

        # Filter by active status (default: only active jobs)
        active = params.get('active', 'true')
        if active.lower() == 'true':
            queryset = queryset.filter(is_active=True)

        # Filter by salary range
        min_salary = params.get('min_salary')
        if min_salary:
            queryset = queryset.filter(salary_min__gte=int(min_salary))

        max_salary = params.get('max_salary')
        if max_salary:
            queryset = queryset.filter(salary_max__lte=int(max_salary))

        return queryset.distinct()   # distinct() avoids duplicates from M2M joins

    def get_schema_fields(self, view):
        return []


class ApplicationStatusFilter(BaseFilterBackend):
    """
    Filter applications by status.
    Supports: ?status=pending&status=reviewed
    """

    def filter_queryset(self, request, queryset, view):
        status = request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_schema_fields(self, view):
        return []
