from django.contrib import admin
from .models import Alert, AlertHistory, NotificationLog


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    """Admin configuration for Alert"""
    list_display = ['user', 'stock', 'alert_type', 'condition_type', 'target_price', 
                   'status', 'is_active', 'created_at']
    list_filter = ['alert_type', 'condition_type', 'status', 'is_active', 'created_at']
    search_fields = ['user__email', 'stock__symbol', 'stock__name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'triggered_at']
    
    actions = ['activate_alerts', 'deactivate_alerts', 'trigger_test_notifications']
    
    def activate_alerts(self, request, queryset):
        updated = queryset.update(status='active', is_active=True)
        self.message_user(request, f'{updated} alerts were activated.')
    activate_alerts.short_description = "Activate selected alerts"
    
    def deactivate_alerts(self, request, queryset):
        updated = queryset.update(status='paused', is_active=False)
        self.message_user(request, f'{updated} alerts were deactivated.')
    deactivate_alerts.short_description = "Deactivate selected alerts"
    
    def trigger_test_notifications(self, request, queryset):
        from .services import AlertService
        service = AlertService()
        count = 0
        for alert in queryset:
            if service.send_test_notification(alert):
                count += 1
        self.message_user(request, f'Sent test notifications for {count} alerts.')
    trigger_test_notifications.short_description = "Send test notifications"


@admin.register(AlertHistory)
class AlertHistoryAdmin(admin.ModelAdmin):
    """Admin configuration for AlertHistory"""
    list_display = ['alert', 'triggered_price', 'triggered_at', 'notification_sent', 'email_sent']
    list_filter = ['triggered_at', 'notification_sent', 'email_sent']
    search_fields = ['alert__user__email', 'alert__stock__symbol']
    ordering = ['-triggered_at']
    readonly_fields = ['triggered_at']
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('alert', 'alert__user', 'alert__stock')


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """Admin configuration for NotificationLog"""
    list_display = ['user', 'notification_type', 'recipient', 'sent_successfully', 'sent_at']
    list_filter = ['notification_type', 'sent_successfully', 'sent_at']
    search_fields = ['user__email', 'recipient', 'subject']
    ordering = ['-sent_at']
    readonly_fields = ['sent_at']
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('user', 'alert')
