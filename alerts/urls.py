from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.AlertListCreateView.as_view(), name='alert-list-create'),
    path('<int:pk>/', views.AlertDetailView.as_view(), name='alert-detail'),
    path('<int:pk>/pause/', views.pause_alert, name='pause-alert'),
    path('<int:pk>/test/', views.test_alert, name='test-alert'),
    path('<int:pk>/duplicate/', views.duplicate_alert, name='duplicate-alert'),
    path('history/', views.AlertHistoryListView.as_view(), name='alert-history'),
    path('notifications/', views.NotificationLogListView.as_view(), name='notification-logs'),
    path('summary/', views.alert_summary, name='alert-summary'),
    path('analytics/', views.alert_analytics, name='alert-analytics'),
    path('bulk-action/', views.bulk_alert_action, name='bulk-action'),
]
