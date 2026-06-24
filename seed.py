"""
Run: python seed.py
Seeds the DB with sample data to test all endpoints.
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from jobs.models import Company, Skill, Job, JobSkill, Application

User = get_user_model()

# Users
employer = User.objects.create_user('employer1', 'emp@test.com', 'pass1234', role='employer')
seeker   = User.objects.create_user('seeker1',   'seek@test.com', 'pass1234', role='job_seeker')

# Skills
python  = Skill.objects.create(name='Python',     category='Backend')
react   = Skill.objects.create(name='React',      category='Frontend')
docker  = Skill.objects.create(name='Docker',     category='DevOps')
django_ = Skill.objects.create(name='Django',     category='Backend')

# Company
company = Company.objects.create(owner=employer, name='TechCorp', location='Lahore', website='https://techcorp.com', description='A great tech company')

# Job
job = Job.objects.create(company=company, title='Backend Developer', description='Build APIs', location='Remote', salary_min=80000, salary_max=120000, job_type='remote')

# JobSkill (manual through table)
JobSkill.objects.create(job=job, skill=python, level='senior', is_required=True)
JobSkill.objects.create(job=job, skill=django_, level='intermediate', is_required=True)
JobSkill.objects.create(job=job, skill=docker, level='beginner', is_required=False)

# Application
Application.objects.create(job=job, applicant=seeker, cover_letter='I love Django!')

print("Seed complete!")
print("  employer: employer1 / pass1234")
print("  seeker:   seeker1   / pass1234")
