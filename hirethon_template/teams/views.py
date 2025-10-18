from django.shortcuts import render
from django.http import JsonResponse
# from .models import Team, TeamMember


def team_list(request):
    # # teams = Team.objects.all()
    # return JsonResponse({
    #     'teams': [
    #         {
    #             'id': team.id,
    #             'name': team.name,
    #             'description': team.description,
    #             'organization': team.organization.name,
    #             'created_by': team.created_by.username,
    #             'created_at': team.created_at,
    #             'updated_at': team.updated_at
    #         }
    #         for team in teams
    #     ]
    # })
    pass


def team_members(request, team_id):
    # try:
    #     team = Team.objects.get(id=team_id)
    #     members = team.members.filter(is_active=True)
    #     return JsonResponse({
    #         'team': {
    #             'id': team.id,
    #             'name': team.name,
    #             'description': team.description,
    #             'organization': team.organization.name
    #         },
    #         'members': [
    #             {
    #                 'id': member.id,
    #                 'user': member.user.username,
    #                 'role': member.role,
    #                 'joined_at': member.joined_at
    #             }
    #             for member in members
    #         ]
    #     })
    # except Team.DoesNotExist:
    #     return JsonResponse({'error': 'Team not found'}, status=404)
    pass
