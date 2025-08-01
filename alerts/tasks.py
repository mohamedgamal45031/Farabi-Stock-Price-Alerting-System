from celery import shared_task
import logging
from .services import AlertService

logger = logging.getLogger(__name__)


@shared_task
def check_all_alerts():
    """Celery task to check all active alerts"""
    try:
        service = AlertService()
        triggered_count = service.check_all_alerts()
        logger.info(f"Checked alerts, triggered {triggered_count}")
        return f"Triggered {triggered_count} alerts"
    except Exception as e:
        logger.error(f"Error checking alerts: {e}")
        return f"Error: {str(e)}"


@shared_task
def check_alert_by_id(alert_id):
    """Celery task to check a specific alert"""
    try:
        from .models import Alert
        alert = Alert.objects.get(id=alert_id, status='active', is_active=True)
        
        service = AlertService()
        if service.check_alert_condition(alert):
            service.trigger_alert(alert)
            logger.info(f"Alert {alert_id} triggered")
            return f"Alert {alert_id} triggered"
        else:
            return f"Alert {alert_id} condition not met"
    except Alert.DoesNotExist:
        logger.error(f"Alert {alert_id} not found or not active")
        return f"Alert {alert_id} not found"
    except Exception as e:
        logger.error(f"Error checking alert {alert_id}: {e}")
        return f"Error: {str(e)}"


@shared_task
def cleanup_old_data():
    """Celery task to clean up old alert data"""
    try:
        service = AlertService()
        alert_count, log_count = service.cleanup_old_alerts(days=30)
        logger.info(f"Cleaned up {alert_count} alerts and {log_count} logs")
        return f"Cleaned up {alert_count} alerts and {log_count} logs"
    except Exception as e:
        logger.error(f"Error cleaning up data: {e}")
        return f"Error: {str(e)}"


@shared_task
def send_test_notification(alert_id):
    """Celery task to send a test notification"""
    try:
        from .models import Alert
        alert = Alert.objects.get(id=alert_id)
        
        service = AlertService()
        success = service.send_test_notification(alert)
        
        if success:
            logger.info(f"Test notification sent for alert {alert_id}")
            return f"Test notification sent for alert {alert_id}"
        else:
            logger.warning(f"Failed to send test notification for alert {alert_id}")
            return f"Failed to send test notification for alert {alert_id}"
    except Alert.DoesNotExist:
        logger.error(f"Alert {alert_id} not found")
        return f"Alert {alert_id} not found"
    except Exception as e:
        logger.error(f"Error sending test notification for alert {alert_id}: {e}")
        return f"Error: {str(e)}"


@shared_task
def send_daily_summary():
    """Celery task to send daily summary to users"""
    try:
        from users.models import CustomUser
        from django.core.mail import send_mail
        from django.conf import settings
        
        users_with_alerts = CustomUser.objects.filter(
            alerts__isnull=False,
            email_notifications=True
        ).distinct()
        
        sent_count = 0
        for user in users_with_alerts:
            try:
                service = AlertService()
                stats = service.get_alert_statistics(user=user)
                
                subject = "Daily Stock Alert Summary"
                message = f"""
Hello {user.first_name or user.username},

Here's your daily stock alert summary:

- Total Alerts: {stats['total_alerts']}
- Active Alerts: {stats['active_alerts']}
- Triggered Today: {stats['triggered_alerts']}

You can manage your alerts by logging into your account.

Best regards,
Stock Alerting System
                """.strip()
                
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=True,
                )
                sent_count += 1
                
            except Exception as e:
                logger.error(f"Error sending summary to {user.email}: {e}")
        
        logger.info(f"Sent daily summary to {sent_count} users")
        return f"Sent daily summary to {sent_count} users"
        
    except Exception as e:
        logger.error(f"Error sending daily summaries: {e}")
        return f"Error: {str(e)}"
