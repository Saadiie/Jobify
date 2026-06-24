from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    # Registration
    path('register/', views.RegisterView.as_view(), name='register'),

    # JWT Authentication (stateless, for mobile/SPA)
    path('login/jwt/', TokenObtainPairView.as_view(), name='jwt-login'),
    path('login/jwt/refresh/', TokenRefreshView.as_view(), name='jwt-refresh'),

    # Session Authentication (stateful, for browsers)
    path('login/session/', views.session_login, name='session-login'),
    path('logout/', views.session_logout, name='logout'),

    # Profile
    path('me/', views.me, name='me'),
]
