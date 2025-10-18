from django.shortcuts import render
from django.http import JsonResponse
# from .models import Swap


def swap_list(request):
    # swaps = Swap.objects.all()
    # return JsonResponse({
    #     'swaps': [
    #         {
    #             'id': swap.id,
    #             'requester': swap.requester.username,
    #             'responder': swap.responder.username,
    #             'original_shift_id': swap.original_shift.id,
    #             'proposed_shift_id': swap.proposed_shift.id,
    #             'status': swap.status,
    #             'reason': swap.reason,
    #             'created_at': swap.created_at,
    #             'updated_at': swap.updated_at
    #         }
    #         for swap in swaps
    #     ]
    # })
    pass
