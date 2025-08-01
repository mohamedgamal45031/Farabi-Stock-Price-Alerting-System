from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('profile/settings/', views.UserProfileSettingsView.as_view(), name='profile-settings'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('stats/', views.user_stats_view, name='stats'),
]
