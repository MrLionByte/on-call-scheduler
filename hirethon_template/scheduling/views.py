from django.shortcuts import render
from django.http import JsonResponse
# from .models import Schedule


def schedule_list(request):
    pass

    # schedules = Schedule.objects.all()
    # return JsonResponse({
    #     'schedules': [
    #         {
    #             'id': schedule.id,
    #             'title': schedule.title,
    #             'description': schedule.description,
    #             'user': schedule.user.username,
    #             'start_time': schedule.start_time,
    #             'end_time': schedule.end_time,
    #             'created_at': schedule.created_at,
    #             'updated_at': schedule.updated_at
    #         }
    #         for schedule in schedules
    #     ]
    # })
