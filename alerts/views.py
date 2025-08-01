from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Count
from .models import Alert, AlertHistory, NotificationLog
from .serializers import (
    AlertSerializer, CreateAlertSerializer, AlertHistorySerializer,
    NotificationLogSerializer, AlertSummarySerializer
)
from .services import AlertService


class AlertListCreateView(generics.ListCreateAPIView):
    """List user's alerts and create new alerts"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CreateAlertSerializer
        return AlertSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Alert.objects.filter(user=user)
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter by alert type
        alert_type = self.request.query_params.get('type', None)
        if alert_type:
            queryset = queryset.filter(alert_type=alert_type)
        
        # Filter by stock
        stock_symbol = self.request.query_params.get('stock', None)
        if stock_symbol:
            queryset = queryset.filter(stock__symbol=stock_symbol)
        
        return queryset.order_by('-created_at')


class AlertDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a specific alert"""
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Alert.objects.filter(user=self.request.user)


class AlertHistoryListView(generics.ListAPIView):
    """List triggered alerts history"""
    serializer_class = AlertHistorySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return AlertHistory.objects.filter(alert__user=user).order_by('-triggered_at')


class NotificationLogListView(generics.ListAPIView):
    """List notification logs for user"""
    serializer_class = NotificationLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        return NotificationLog.objects.filter(user=user).order_by('-sent_at')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def pause_alert(request, pk):
    """Pause/unpause an alert"""
    try:
        alert = Alert.objects.get(id=pk, user=request.user)
        action = request.data.get('action', 'pause')
        
        if action == 'pause':
            alert.status = 'paused'
            alert.is_active = False
            message = 'Alert paused successfully'
        elif action == 'activate':
            alert.status = 'active'
            alert.is_active = True
            message = 'Alert activated successfully'
        else:
            return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
        
        alert.save()
        return Response({'message': message, 'alert': AlertSerializer(alert).data})
        
    except Alert.DoesNotExist:
        return Response({'error': 'Alert not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def test_alert(request, pk):
    """Test an alert by sending a test notification"""
    try:
        alert = Alert.objects.get(id=pk, user=request.user)
        alert_service = AlertService()
        
        # Send test notification
        success = alert_service.send_test_notification(alert)
        
        if success:
            return Response({'message': 'Test notification sent successfully'})
        else:
            return Response({'error': 'Failed to send test notification'}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Alert.DoesNotExist:
        return Response({'error': 'Alert not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def alert_summary(request):
    """Get alert summary for the user"""
    user = request.user
    
    # Get alert counts
    total_alerts = user.alerts.count()
    active_alerts = user.alerts.filter(status='active').count()
    triggered_alerts = user.alerts.filter(status='triggered').count()
    paused_alerts = user.alerts.filter(status='paused').count()
    
    # Get alerts by type
    alerts_by_type = user.alerts.values('alert_type').annotate(count=Count('id'))
    alerts_by_type_dict = {item['alert_type']: item['count'] for item in alerts_by_type}
    
    # Get recent triggers (last 10)
    recent_triggers = AlertHistory.objects.filter(
        alert__user=user
    ).order_by('-triggered_at')[:10]
    
    summary_data = {
        'total_alerts': total_alerts,
        'active_alerts': active_alerts,
        'triggered_alerts': triggered_alerts,
        'paused_alerts': paused_alerts,
        'alerts_by_type': alerts_by_type_dict,
        'recent_triggers': AlertHistorySerializer(recent_triggers, many=True).data
    }
    
    return Response(summary_data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def bulk_alert_action(request):
    """Perform bulk actions on alerts"""
    alert_ids = request.data.get('alert_ids', [])
    action = request.data.get('action', '')
    
    if not alert_ids or not action:
        return Response({'error': 'alert_ids and action are required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    # Get user's alerts
    alerts = Alert.objects.filter(id__in=alert_ids, user=request.user)
    
    if action == 'pause':
        alerts.update(status='paused', is_active=False)
        message = f'Paused {alerts.count()} alerts'
    elif action == 'activate':
        alerts.update(status='active', is_active=True)
        message = f'Activated {alerts.count()} alerts'
    elif action == 'delete':
        count = alerts.count()
        alerts.delete()
        message = f'Deleted {count} alerts'
    else:
        return Response({'error': 'Invalid action'}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({'message': message})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def alert_analytics(request):
    """Get analytics data for user's alerts"""
    user = request.user
    
    # Get time-based data (last 30 days)
    thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
    
    # Alerts created over time
    alerts_created = Alert.objects.filter(
        user=user,
        created_at__gte=thirty_days_ago
    ).extra(
        select={'day': 'date(created_at)'}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    # Alerts triggered over time
    alerts_triggered = AlertHistory.objects.filter(
        alert__user=user,
        triggered_at__gte=thirty_days_ago
    ).extra(
        select={'day': 'date(triggered_at)'}
    ).values('day').annotate(count=Count('id')).order_by('day')
    
    # Most active stocks (by alert count)
    active_stocks = user.alerts.values(
        'stock__symbol', 'stock__name'
    ).annotate(
        alert_count=Count('id')
    ).order_by('-alert_count')[:10]
    
    # Success rate of notifications
    total_notifications = NotificationLog.objects.filter(user=user).count()
    successful_notifications = NotificationLog.objects.filter(
        user=user, sent_successfully=True
    ).count()
    success_rate = (successful_notifications / total_notifications * 100) if total_notifications > 0 else 0
    
    return Response({
        'alerts_created_timeline': list(alerts_created),
        'alerts_triggered_timeline': list(alerts_triggered),
        'most_active_stocks': list(active_stocks),
        'notification_success_rate': round(success_rate, 2),
        'total_notifications': total_notifications,
        'successful_notifications': successful_notifications
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def duplicate_alert(request, pk):
    """Duplicate an existing alert"""
    try:
        original_alert = Alert.objects.get(id=pk, user=request.user)
        
        # Create a copy
        new_alert = Alert.objects.create(
            user=original_alert.user,
            stock=original_alert.stock,
            alert_type=original_alert.alert_type,
            condition_type=original_alert.condition_type,
            target_price=original_alert.target_price,
            duration_minutes=original_alert.duration_minutes,
            email_notification=original_alert.email_notification,
            status='active',
            is_active=True
        )
        
        return Response({
            'message': 'Alert duplicated successfully',
            'alert': AlertSerializer(new_alert).data
        })
        
    except Alert.DoesNotExist:
        return Response({'error': 'Alert not found'}, status=status.HTTP_404_NOT_FOUND)
