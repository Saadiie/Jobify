from django.urls import path
from . import views

urlpatterns = [
    # Skills
    path('skills/', views.SkillListCreateView.as_view(), name='skill-list'),

    # Companies
    path('companies/', views.CompanyListView.as_view(), name='company-list'),
    path('companies/create/', views.CompanyCreateView.as_view(), name='company-create'),
    path('companies/<int:pk>/', views.CompanyDetailView.as_view(), name='company-detail'),

    # Jobs
    path('jobs/', views.JobListView.as_view(), name='job-list'),
    path('jobs/create/', views.JobCreateView.as_view(), name='job-create'),
    path('jobs/<int:pk>/', views.JobDetailView.as_view(), name='job-detail'),
    path('jobs/<int:pk>/edit/', views.JobUpdateDeleteView.as_view(), name='job-update'),

    # Applications
    path('jobs/<int:job_id>/apply/', views.ApplyToJobView.as_view(), name='job-apply'),
    path('jobs/<int:job_id>/applications/', views.JobApplicationListView.as_view(), name='job-applications'),
    path('my-applications/', views.MyApplicationsView.as_view(), name='my-applications'),
    path('applications/<int:pk>/status/', views.ApplicationStatusUpdateView.as_view(), name='application-status'),

    # ORM demo
    path('orm-demo/', views.orm_demo, name='orm-demo'),
]
