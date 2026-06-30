from django.db import models
from .job import Job
from .skill import Skill


class JobSkill(models.Model):
    """
    Manual M2M through table: Job <-> Skill
    Extra field: level (beginner/intermediate/senior)
    THIS IS THE N+1 PROBLEM SOURCE — fixed via prefetch_related
    """
    LEVEL = [('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('senior', 'Senior')]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='job_skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='job_skills')
    level = models.CharField(max_length=20, choices=LEVEL, default='intermediate')
    is_required = models.BooleanField(default=True)

    class Meta:
        unique_together = ('job', 'skill')

    def __str__(self):
        return f"{self.job.title} needs {self.skill.name} ({self.level})"
