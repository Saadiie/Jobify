from django.db import models


class Skill(models.Model):
    """Standalone skill (Python, React, Docker, etc.)"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name
