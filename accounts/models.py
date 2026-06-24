from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """Extended user with role: employer or job_seeker"""
    ROLE_CHOICES = [
        ('employer', 'Employer'),
        ('job_seeker', 'Job Seeker'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='job_seeker')
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
