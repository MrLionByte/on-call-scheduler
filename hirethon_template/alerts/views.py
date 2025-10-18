from django.shortcuts import render
from django.http import JsonResponse
# from .models import Alert


def alert_list(request):
    # alerts = Alert.objects.all()
    alerts = [
        {
            'id': 1,
            'title': 'Test Alert',
            'message': 'This is a test alert message',
            'user': 'testuser',
            'alert_type': 'info',
            'priority': 'medium',
            'is_read': False,
            'created_at': '2021-01-01 12:00:00',
            'updated_at': '2021-01-01 12:00:00',
        },
        {
            'id': 2,
            'title': 'Test Alert 2',
            'message': 'This is a test alert message 2',
            'user': 'testuser2',
            'alert_type': 'warning',
            'priority': 'high',
            'is_read': False,
            'created_at': '2021-01-01 12:00:00',
            'updated_at': '2021-01-01 12:00:00',
        }
    ]
    return JsonResponse({
        'alerts': alerts
    })
