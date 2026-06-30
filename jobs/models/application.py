from django.db import models
from django.conf import settings
from .job import Job


class Application(models.Model):
    """ForeignKey: Application -> Job, Application -> User"""
    STATUS = [('pending', 'Pending'), ('reviewed', 'Reviewed'),
              ('accepted', 'Accepted'), ('rejected', 'Rejected')]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.username} -> {self.job.title}"
