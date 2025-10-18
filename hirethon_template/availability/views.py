from django.shortcuts import render
from django.http import JsonResponse
# from .models import Availability


def availability_list(request):
    pass

    # availabilities = Availability.objects.all()
    # return JsonResponse({
    #     'availabilities': [
    #         {
    #             'id': availability.id,
    #             'user': availability.user.username,
    #             'status': availability.status,
    #             'start_time': availability.start_time,
    #             'end_time': availability.end_time,
    #             'notes': availability.notes,
    #             'created_at': availability.created_at,
    #             'updated_at': availability.updated_at
    #         }
    #         for availability in availabilities
    #     ]
    # })
