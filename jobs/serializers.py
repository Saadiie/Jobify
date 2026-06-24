from rest_framework import serializers
from .models import Company, Skill, Job, JobSkill, Application


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category']


class JobSkillSerializer(serializers.ModelSerializer):
    """
    Serializer for the through table (JobSkill).
    Includes skill details + level + is_required from the through table.
    """
    skill_name = serializers.CharField(source='skill.name', read_only=True)
    skill_category = serializers.CharField(source='skill.category', read_only=True)

    class Meta:
        model = JobSkill
        fields = ['skill', 'skill_name', 'skill_category', 'level', 'is_required']


class CompanySerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    total_jobs = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = ['id', 'name', 'website', 'location', 'description',
                  'owner_username', 'total_jobs', 'created_at']
        read_only_fields = ['owner_username', 'created_at']

    def get_total_jobs(self, obj):
        # obj.jobs is the related_name on Job.company ForeignKey
        # prefetch_related('jobs') in the view prevents N+1 here
        return obj.jobs.filter(is_active=True).count()


class JobListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for LIST view (fewer fields = faster).
    N+1 FIX: company is accessed here — must select_related('company') in view.
    """
    company_name = serializers.CharField(source='company.name', read_only=True)
    company_location = serializers.CharField(source='company.location', read_only=True)
    skills_count = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = ['id', 'title', 'company_name', 'company_location',
                  'job_type', 'location', 'salary_min', 'salary_max',
                  'skills_count', 'created_at']

    def get_skills_count(self, obj):
        # obj.job_skills is prefetched in the view — no extra query
        return obj.job_skills.count()


class JobDetailSerializer(serializers.ModelSerializer):
    """
    Full serializer for RETRIEVE/CREATE/UPDATE.
    N+1 FIX: job_skills prefetched via prefetch_related('job_skills__skill')
    """
    company = CompanySerializer(read_only=True)
    job_skills = JobSkillSerializer(many=True, read_only=True)  # Through table data

    class Meta:
        model = Job
        fields = ['id', 'title', 'description', 'company', 'location',
                  'salary_min', 'salary_max', 'job_type', 'is_active',
                  'job_skills', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class JobCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating a job with skills (through table).
    Accepts: { title, description, ..., skills: [{skill: 1, level: "senior", is_required: true}] }
    """
    skills = JobSkillSerializer(source='job_skills', many=True, required=False)

    class Meta:
        model = Job
        fields = ['id', 'title', 'description', 'location', 'salary_min',
                  'salary_max', 'job_type', 'is_active', 'skills']

    def create(self, validated_data):
        skills_data = validated_data.pop('job_skills', [])

        # company is set from the view (request.user.company)
        job = Job.objects.create(**validated_data)

        # Manually create through table records (NOT job.skills.add() — that's built-in)
        for skill_data in skills_data:
            JobSkill.objects.create(
                job=job,
                skill=skill_data['skill'],
                level=skill_data.get('level', 'intermediate'),
                is_required=skill_data.get('is_required', True)
            )
        return job

    def update(self, instance, validated_data):
        skills_data = validated_data.pop('job_skills', None)

        # Update job fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update through table if skills provided
        if skills_data is not None:
            instance.job_skills.all().delete()  # Clear old
            for skill_data in skills_data:
                JobSkill.objects.create(
                    job=instance,
                    skill=skill_data['skill'],
                    level=skill_data.get('level', 'intermediate'),
                    is_required=skill_data.get('is_required', True)
                )
        return instance


class ApplicationSerializer(serializers.ModelSerializer):
    applicant_username = serializers.CharField(source='applicant.username', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)

    class Meta:
        model = Application
        fields = ['id', 'job', 'job_title', 'applicant', 'applicant_username',
                  'cover_letter', 'status', 'applied_at']
        read_only_fields = ['applicant', 'applicant_username', 'job_title',
                            'status', 'applied_at']
