"""
Models package - split into separate files for clarity.
Django requires all models importable from `jobs.models` for migrations to work.
"""
from .company import Company
from .skill import Skill
from .job import Job
from .job_skill import JobSkill
from .application import Application

__all__ = ['Company', 'Skill', 'Job', 'JobSkill', 'Application']
