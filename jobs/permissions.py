from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsEmployer(BasePermission):
    """
    Custom Permission: Only users with role='employer' can access.
    Used for: creating companies, posting jobs
    """
    message = "Only employers can perform this action."

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'employer'
        )


class IsJobSeeker(BasePermission):
    """
    Custom Permission: Only users with role='job_seeker' can access.
    Used for: applying to jobs
    """
    message = "Only job seekers can perform this action."

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'job_seeker'
        )


class IsOwnerOrReadOnly(BasePermission):
    """
    Custom Object-Level Permission:
    - Anyone can READ (GET, HEAD, OPTIONS)
    - Only the OWNER can WRITE (POST, PUT, PATCH, DELETE)

    Works for: Company (owner field), Job (company.owner)
    """
    message = "You must be the owner to modify this resource."

    def has_object_permission(self, request, view, obj):
        # SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS') — allow all
        if request.method in SAFE_METHODS:
            return True

        # Check ownership: obj could be Company or Job
        if hasattr(obj, 'owner'):
            return obj.owner == request.user          # Company.owner
        if hasattr(obj, 'company'):
            return obj.company.owner == request.user  # Job.company.owner

        return False


class IsApplicantOrEmployer(BasePermission):
    """
    Custom Object-Level Permission for Applications:
    - Applicant can view/withdraw their own application
    - Employer (job owner) can view and update status
    - No one else
    """
    message = "Access denied: Not your application or job."

    def has_object_permission(self, request, view, obj):
        user = request.user
        is_applicant = obj.applicant == user
        is_job_owner = obj.job.company.owner == user
        return is_applicant or is_job_owner


class ReadOnly(BasePermission):
    """
    Allow read-only access to anyone (authenticated or not).
    Used for: public job listings, skill list
    """
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS
