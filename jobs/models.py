from django.db import models
from django.conf import settings


class Company(models.Model):
    """ForeignKey: Company -> User (employer owns one company)"""
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='company'
    )
    name = models.CharField(max_length=200)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name


class Skill(models.Model):
    """Standalone skill (Python, React, Docker, etc.)"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class Job(models.Model):
    """
    ForeignKey: Job -> Company  (many jobs per company)
    M2M through JobSkill: Job <-> Skill (manual, NOT Django built-in)
    """
    JOB_TYPE = [('full_time','Full Time'),('part_time','Part Time'),('contract','Contract'),('remote','Remote')]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE, default='full_time')
    is_active = models.BooleanField(default=True)
    skills = models.ManyToManyField(Skill, through='JobSkill', related_name='jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} @ {self.company.name}"


class JobSkill(models.Model):
    """
    Manual M2M through table: Job <-> Skill
    Extra field: level (beginner/intermediate/senior)
    THIS IS THE N+1 PROBLEM SOURCE — fixed via prefetch_related
    """
    LEVEL = [('beginner','Beginner'),('intermediate','Intermediate'),('senior','Senior')]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='job_skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='job_skills')
    level = models.CharField(max_length=20, choices=LEVEL, default='intermediate')
    is_required = models.BooleanField(default=True)

    class Meta:
        unique_together = ('job', 'skill')

    def __str__(self):
        return f"{self.job.title} needs {self.skill.name} ({self.level})"


class Application(models.Model):
    """ForeignKey: Application -> Job, Application -> User"""
    STATUS = [('pending','Pending'),('reviewed','Reviewed'),('accepted','Accepted'),('rejected','Rejected')]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.username} -> {self.job.title}"
