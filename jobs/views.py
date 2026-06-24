from django.db.models import Count, Prefetch
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.response import Response

from .filters import JobFilter, ApplicationStatusFilter
from .models import Application, Company, Job, JobSkill, Skill
from .permissions import IsApplicantOrEmployer, IsEmployer, IsJobSeeker, IsOwnerOrReadOnly
from .serializers import (
    ApplicationSerializer, CompanySerializer, JobCreateSerializer,
    JobDetailSerializer, JobListSerializer, SkillSerializer,
)


class SkillListCreateView(generics.ListCreateAPIView):
    queryset = Skill.objects.all().order_by('category', 'name')
    serializer_class = SkillSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsEmployer()]
        return [AllowAny()]


class CompanyListView(generics.ListAPIView):
    serializer_class = CompanySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        # N+1 FIX: prefetch_related for reverse FK (company.jobs)
        return Company.objects.prefetch_related('jobs').order_by('-created_at')


class CompanyCreateView(generics.CreateAPIView):
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class CompanyDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CompanySerializer
    permission_classes = [IsOwnerOrReadOnly]

    def get_queryset(self):
        return Company.objects.select_related('owner').prefetch_related(
            Prefetch('jobs', queryset=Job.objects.prefetch_related('job_skills__skill'))
        )


class JobListView(generics.ListAPIView):
    """
    N+1 PROBLEM DEMO:
      BAD:  Job.objects.all() then job.company.name in loop = N+1 queries
      FIX:  select_related('company') = 1 JOIN query
            prefetch_related('job_skills__skill') = 2 queries total
    """
    serializer_class = JobListSerializer
    permission_classes = [AllowAny]
    filter_backends = [JobFilter]

    def get_queryset(self):
        return (
            Job.objects
            .select_related('company')
            .prefetch_related(
                Prefetch('job_skills', queryset=JobSkill.objects.select_related('skill'))
            )
            .annotate(applications_count=Count('applications'))
            .order_by('-created_at')
        )


class JobDetailView(generics.RetrieveAPIView):
    serializer_class = JobDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            Job.objects
            .select_related('company__owner')
            .prefetch_related('job_skills__skill')
        )


class JobCreateView(generics.CreateAPIView):
    serializer_class = JobCreateSerializer
    permission_classes = [IsAuthenticated, IsEmployer]

    def perform_create(self, serializer):
        try:
            company = Company.objects.get(owner=self.request.user)
        except Company.DoesNotExist:
            from rest_framework.exceptions import ValidationError
            raise ValidationError("Create a company profile first.")
        serializer.save(company=company)


class JobUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return JobCreateSerializer
        return JobDetailSerializer

    def get_queryset(self):
        return Job.objects.select_related('company__owner').prefetch_related('job_skills__skill')


class JobApplicationListView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated, IsEmployer]
    filter_backends = [ApplicationStatusFilter]

    def get_queryset(self):
        return (
            Application.objects
            .filter(job_id=self.kwargs['job_id'], job__company__owner=self.request.user)
            .select_related('applicant', 'job')
            .order_by('-applied_at')
        )


class ApplyToJobView(generics.CreateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated, IsJobSeeker]

    def perform_create(self, serializer):
        job = generics.get_object_or_404(Job, pk=self.kwargs['job_id'], is_active=True)
        serializer.save(applicant=self.request.user, job=job)


class MyApplicationsView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [ApplicationStatusFilter]

    def get_queryset(self):
        return (
            Application.objects
            .filter(applicant=self.request.user)
            .select_related('job__company')
            .order_by('-applied_at')
        )


class ApplicationStatusUpdateView(generics.UpdateAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated, IsApplicantOrEmployer]
    http_method_names = ['patch']

    def get_queryset(self):
        return Application.objects.select_related('job__company__owner', 'applicant')

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        if request.user != instance.job.company.owner:
            return Response({'error': 'Only the employer can update status.'}, status=status.HTTP_403_FORBIDDEN)
        status_val = request.data.get('status')
        if status_val not in ['pending', 'reviewed', 'accepted', 'rejected']:
            return Response({'error': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        instance.status = status_val
        instance.save(update_fields=['status'])
        return Response(ApplicationSerializer(instance).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def orm_demo(request):
    """Demonstrates all ORM query types in one place."""
    try:
        first_job = Job.objects.get(pk=1)
        job_title = first_job.title
    except Job.DoesNotExist:
        job_title = "No jobs yet (seed data first)"

    return Response({
        "orm_queries": {
            "1_get": f"Job.objects.get(pk=1) → '{job_title}'",
            "2_filter": f"Job.objects.filter(is_active=True).count() → {Job.objects.filter(is_active=True).count()}",
            "3_select_related": "select_related('company') → FK join in 1 SQL query (fixes N+1)",
            "4_prefetch_related": "prefetch_related('job_skills__skill') → 2 queries for M2M (fixes N+1)",
            "5_annotate": f"annotate(job_count=Count('jobs')) → computed field per company",
            "6_values": f"Skill.objects.values('name','category') → {list(Skill.objects.values('name','category')[:3])}",
            "7_exists": f"JobSkill.objects.filter(level='senior').exists() → {JobSkill.objects.filter(level='senior').exists()}",
            "8_only": "Job.objects.only('id','title') → fetch specific columns only",
        },
        "n_plus_1": {
            "problem": "Loop over jobs, access job.company.name → 1 + N queries",
            "fix_fk": "select_related('company') → 1 JOIN query",
            "fix_m2m": "prefetch_related('job_skills__skill') → 2 queries regardless of job count",
        }
    })
