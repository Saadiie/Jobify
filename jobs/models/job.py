from django.db import models
from .company import Company
from .skill import Skill


class Job(models.Model):
    """
    ForeignKey: Job -> Company  (many jobs per company)
    M2M through JobSkill: Job <-> Skill (manual, NOT Django built-in)
    """
    JOB_TYPE = [('full_time', 'Full Time'), ('part_time', 'Part Time'),
                ('contract', 'Contract'), ('remote', 'Remote')]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=200)
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE, default='full_time')
    is_active = models.BooleanField(default=True)
    skills = models.ManyToManyField(Skill, through='jobs.JobSkill', related_name='jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} @ {self.company.name}"
