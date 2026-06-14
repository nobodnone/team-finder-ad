import json
from http import HTTPStatus

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from core.constants import (
    PARTICIPANT_ACTION_ADD,
    PARTICIPANT_ACTION_REMOVE,
    PROJECT_STATUS_CLOSED,
    PROJECT_STATUS_OPEN,
    PROJECTS_PER_PAGE,
    SKILLS_AUTOCOMPLETE_LIMIT,
)
from core.utils import check_project_owner
from .forms import ProjectForm
from .models import Project, Skill


def project_list(request):
    all_skills = Skill.objects.all()
    active_skill = request.GET.get('skill', '').strip()

    projects = Project.objects.filter(status=PROJECT_STATUS_OPEN)
    if active_skill:
        projects = projects.filter(skills__name=active_skill)

    paginator = Paginator(projects, PROJECTS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'projects': page_obj,
        'page_obj': page_obj,
        'all_skills': all_skills,
        'active_skill': active_skill,
    }
    return render(request, 'projects/project_list.html', context)


@login_required
def project_create(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        form.save_m2m()
        project.participants.add(request.user)
        return redirect(reverse('projects:detail', kwargs={'project_id': project.id}))

    context = {'form': form, 'is_edit': False}
    return render(request, 'projects/create-project.html', context)


@login_required
def project_edit(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    check_project_owner(request, project)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Проект успешно обновлён!')
            return redirect(reverse('projects:detail', kwargs={'project_id': project_id}))
        messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = ProjectForm(instance=project)

    context = {'form': form, 'is_edit': True}
    return render(request, 'projects/create-project.html', context)


def project_detail(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related('owner').prefetch_related('skills', 'participants'),
        id=project_id
    )
    if project.status == PROJECT_STATUS_CLOSED:
        check_project_owner(request, project)
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
@require_POST
def project_complete(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    check_project_owner(request, project)
    project.status = PROJECT_STATUS_CLOSED
    project.save(update_fields=['status'])
    return JsonResponse({'status': 'ok', 'project_status': PROJECT_STATUS_CLOSED})


@login_required
@require_POST
def participate(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    if project.status == PROJECT_STATUS_CLOSED:
        return JsonResponse(
            {'error': 'Проект закрыт'},
            status=HTTPStatus.FORBIDDEN,
        )
    if request.user == project.owner:
        return JsonResponse(
            {'error': 'Автор не может покинуть собственный проект'},
            status=HTTPStatus.FORBIDDEN,
        )

    is_participant = project.participants.filter(id=request.user.id).exists()
    if is_participant:
        project.participants.remove(request.user)
        action = PARTICIPANT_ACTION_REMOVE
    else:
        project.participants.add(request.user)
        action = PARTICIPANT_ACTION_ADD

    return JsonResponse({
        'status': 'ok',
        'participation_status': action,
        'project_id': project_id,
        'participants_count': project.participants.count(),
        'is_participant': not is_participant,
    })


@login_required
def skill_search(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return JsonResponse([], safe=False)

    skills = Skill.objects.filter(name__istartswith=query).order_by('name')[:SKILLS_AUTOCOMPLETE_LIMIT]
    results = [{'id': skill.id, 'name': skill.name} for skill in skills]
    return JsonResponse(results, safe=False)


@login_required
@require_POST
def skill_add(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    check_project_owner(request, project)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Некорректный JSON'}, status=HTTPStatus.BAD_REQUEST)

    skill_id = data.get('skill_id')
    skill_name = data.get('name')

    if skill_id is None and skill_name is None:
        return JsonResponse(
            {'error': 'Необходимо передать skill_id или name'},
            status=HTTPStatus.BAD_REQUEST,
        )

    if skill_id:
        skill = get_object_or_404(Skill, id=skill_id)
        created = False
    else:
        skill, created = Skill.objects.get_or_create(name=skill_name.strip())

    already_added = project.skills.filter(id=skill.id).exists()
    if not already_added:
        project.skills.add(skill)

    return JsonResponse({
        'skill_id': skill.id,
        'name': skill.name,
        'created': created,
        'added': not already_added,
    })


@login_required
@require_POST
def skill_remove(request, project_id, skill_id):
    project = get_object_or_404(Project, id=project_id)
    check_project_owner(request, project)
    skill = get_object_or_404(Skill, id=skill_id)

    if not project.skills.filter(id=skill.id).exists():
        return JsonResponse(
            {'error': 'Навык не найден в проекте'},
            status=HTTPStatus.NOT_FOUND,
        )

    project.skills.remove(skill)
    return JsonResponse({'status': 'ok', 'skill_id': skill_id})
